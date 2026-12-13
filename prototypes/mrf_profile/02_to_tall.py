"""Convert a CMS v3.0 *wide* CSV MRF into tall Parquet with DuckDB.

Usage: python -I 02_to_tall.py <mrf.csv> <outdir>

Outputs (in <outdir>):
  meta.json            hospital-level metadata from rows 1-2
  items.parquet        one row per wide data row (item/service), typed
  rates.parquet        one row per item x payer x plan with any payer data (normalized)
  tall_denorm.parquet  rates joined back to item columns (one fat table, CMS "tall"-like)
"""
import csv, json, sys, time, os
import duckdb

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
t0 = time.time()

# ---- 1. rows 1-3 with the stdlib csv module (they are not part of the table) ----
csv.field_size_limit(10**9)
with open(src, newline='', encoding='utf-8-sig') as f:   # -sig strips a BOM if present
    r = csv.reader(f)
    h1, v1, h3 = next(r), next(r), next(r)
meta = {}
for k, v in zip(h1, v1):
    k = k.strip()
    if not k:
        continue
    if k.lower().startswith('to the best of its knowledge'):
        k = 'attestation'
    meta[k] = v.strip()
# license header carries the state: license_number|UT
for k in list(meta):
    if k.lower().startswith('license_number|'):
        meta['license_state'] = k.split('|', 1)[1].strip()
        meta['license_number'] = meta.pop(k)
json.dump(meta, open(f'{outdir}/meta.json', 'w'), indent=1)

# ---- 2. classify row-3 headers: fixed item columns vs payer|plan columns ----
PLAN_FIELDS = {  # header token -> output column
    'negotiated_dollar': 'negotiated_dollar', 'negotiated_percentage': 'negotiated_percentage',
    'negotiated_algorithm': 'negotiated_algorithm', 'methodology': 'methodology',
    'median_amount': 'median_amount', '10th_percentile': 'p10_amount',
    '90th_percentile': 'p90_amount', 'count': 'allowed_count',
    'additional_payer_notes': 'additional_payer_notes',
}
fixed, plans = [], {}
for col in h3:
    p = [x.strip() for x in col.split('|')]
    if p[0].lower() == 'standard_charge' and len(p) == 4:           # standard_charge|payer|plan|field
        plans.setdefault((p[1], p[2]), {})[PLAN_FIELDS[p[3].lower()]] = col
    elif p[0].lower() in PLAN_FIELDS and len(p) == 3:                # median_amount|payer|plan etc.
        plans.setdefault((p[1], p[2]), {})[PLAN_FIELDS[p[0].lower()]] = col
    else:
        fixed.append(col)
print(f'{len(h3)} columns: {len(fixed)} item columns, {len(plans)} payer/plan combos')

def q(c):  # quote an identifier
    return '"' + c.replace('"', '""') + '"'
def s(v):  # quote a string literal
    return "'" + v.replace("'", "''") + "'"
def clean(c):  # empty/whitespace -> NULL
    return f"NULLIF(TRIM({q(c)}), '')"
def num(c):  # strip $ and thousands separators, then cast; bad values -> NULL
    return f"TRY_CAST(REPLACE(REPLACE(NULLIF(TRIM({q(c)}), ''), '$', ''), ',', '') AS DOUBLE)"

con = duckdb.connect()
con.execute("SET memory_limit='8GB'; SET threads=4; SET preserve_insertion_order=true")

# ---- 3. load the wide table, everything as VARCHAR (never let the sniffer guess types) ----
# skip=2 drops rows 1-2; row 3 becomes the header. Explicit dialect: RFC 4180.
con.execute(f"""
CREATE TABLE wide AS
SELECT row_number() OVER () AS item_id, *
FROM read_csv({s(src)}, skip=2, header=true, all_varchar=true, delim=',', quote='"',
              escape='"', strict_mode=true, max_line_size=10000000, sample_size=-1)
""")
nwide = con.execute("SELECT count(*) FROM wide").fetchall()[0][0]
print(f'wide rows: {nwide}  ({time.time()-t0:.1f}s)')

# ---- 4. items table ----
code_cols = sorted({c.split('|')[1] for c in fixed if c.lower().startswith('code|')}, key=int)
item_sel = ['item_id', f"{clean('description')} AS description"]
for i in code_cols:
    item_sel += [f"{clean(f'code|{i}')} AS code_{i}",
                 f"UPPER({clean(f'code|{i}|type')}) AS code_{i}_type"]
for c, alias in [('billing_class', 'billing_class'), ('setting', 'setting'),
                 ('drug_type_of_measurement', 'drug_type_of_measurement'),
                 ('modifiers', 'modifiers'), ('additional_generic_notes', 'additional_generic_notes')]:
    if c in fixed:
        item_sel.append(f"{clean(c)} AS {alias}")
for c, alias in [('drug_unit_of_measurement', 'drug_unit_of_measurement'),
                 ('standard_charge|gross', 'gross_charge'),
                 ('standard_charge|discounted_cash', 'discounted_cash'),
                 ('standard_charge|min', 'deidentified_min'),
                 ('standard_charge|max', 'deidentified_max')]:
    if c in fixed:
        item_sel.append(f"{num(c)} AS {alias}")
con.execute(f"CREATE TABLE items AS SELECT {', '.join(item_sel)} FROM wide")
con.execute(f"COPY items TO {s(outdir + '/items.parquet')} (FORMAT parquet, COMPRESSION zstd)")

# ---- 5. rates: one SELECT per payer/plan, UNION ALL, keep rows with any payer data ----
str_fields = ['negotiated_algorithm', 'methodology', 'allowed_count', 'additional_payer_notes']
parts = []
for (payer, plan), cols in plans.items():
    sel = [f"item_id", f"{s(payer)} AS payer_name", f"{s(plan)} AS plan_name"]
    for f_ in ['negotiated_dollar', 'negotiated_percentage', 'median_amount', 'p10_amount', 'p90_amount']:
        sel.append(f"{num(cols[f_])} AS {f_}" if f_ in cols else f"NULL::DOUBLE AS {f_}")
    for f_ in str_fields:
        expr = clean(cols[f_]) if f_ in cols else 'NULL::VARCHAR'
        if f_ == 'methodology':
            expr = f"LOWER({expr})"
        sel.append(f"{expr} AS {f_}")
    # raw text of the numeric fields too, so bad values can be audited after the cast
    sel.append(f"{clean(cols['negotiated_dollar'])} AS negotiated_dollar_raw")
    anycol = ' OR '.join(f"{clean(c)} IS NOT NULL" for c in cols.values())
    parts.append(f"SELECT {', '.join(sel)} FROM wide WHERE {anycol}")
con.execute("CREATE TABLE rates AS " + "\nUNION ALL\n".join(parts))
con.execute(f"COPY (SELECT * EXCLUDE (negotiated_dollar_raw) FROM rates ORDER BY item_id, payer_name, plan_name) "
            f"TO {s(outdir + '/rates.parquet')} (FORMAT parquet, COMPRESSION zstd)")
con.execute(f"COPY (SELECT * FROM rates WHERE negotiated_dollar_raw IS NOT NULL AND negotiated_dollar IS NULL) "
            f"TO {s(outdir + '/bad_dollar_values.csv')} (HEADER)")

# ---- 6. denormalized tall (closest to the CMS tall layout) ----
con.execute(f"""COPY (SELECT i.*, r.* EXCLUDE (item_id, negotiated_dollar_raw)
                     FROM rates r JOIN items i USING (item_id) ORDER BY item_id, payer_name, plan_name)
               TO {s(outdir + '/tall_denorm.parquet')} (FORMAT parquet, COMPRESSION zstd)""")

# ---- 7. de-duplicate: the wide layout repeats an item on several rows when a payer has >1 rate
#         (Cartesian product of rate variants). Collapse to a natural item key, keep distinct rate tuples.
NATKEY = ["upper(description)"] + [f"code_{i}" for i in code_cols] + [f"code_{i}_type" for i in code_cols] + \
         ["setting", "billing_class", "modifiers", "drug_unit_of_measurement", "drug_type_of_measurement"]
con.execute(f"""CREATE TABLE ikey AS SELECT item_id, dense_rank() OVER (ORDER BY {', '.join(NATKEY)}) AS item_key FROM items""")
con.execute(f"""COPY (SELECT DISTINCT ON (k.item_key) k.item_key, i.* EXCLUDE (item_id, deidentified_min, deidentified_max)
                      FROM items i JOIN ikey k USING (item_id) ORDER BY k.item_key, i.item_id)
               TO {s(outdir + '/items_dedup.parquet')} (FORMAT parquet, COMPRESSION zstd)""")
con.execute(f"""COPY (SELECT DISTINCT k.item_key, r.* EXCLUDE (item_id, negotiated_dollar_raw)
                      FROM rates r JOIN ikey k USING (item_id) ORDER BY ALL)
               TO {s(outdir + '/rates_dedup.parquet')} (FORMAT parquet, COMPRESSION zstd)""")
ndedup = con.execute(f"SELECT count(*) FROM '{outdir}/rates_dedup.parquet'").fetchall()[0][0]
nitems = con.execute(f"SELECT count(*) FROM '{outdir}/items_dedup.parquet'").fetchall()[0][0]

nrates = con.execute("SELECT count(*) FROM rates").fetchall()[0][0]
sizes = {fn: os.path.getsize(f'{outdir}/{fn}') for fn in
         ['items.parquet', 'rates.parquet', 'tall_denorm.parquet', 'items_dedup.parquet', 'rates_dedup.parquet']}
csv_size = os.path.getsize(src)
print(json.dumps({'csv_bytes': csv_size, 'wide_rows': nwide, 'plans': len(plans),
                  'tall_rows_if_every_cell': nwide * len(plans), 'tall_rows_nonempty': nrates,
                  'distinct_items': nitems, 'rates_after_dedup': ndedup,
                  'parquet_bytes': sizes,
                  'ratio_csv_to_items_plus_rates': round(csv_size / (sizes['items.parquet'] + sizes['rates.parquet']), 1),
                  'ratio_csv_to_denorm': round(csv_size / sizes['tall_denorm.parquet'], 1),
                  'seconds': round(time.time() - t0, 1)}, indent=1))
