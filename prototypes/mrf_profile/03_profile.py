"""Profile items/rates parquet produced by 02_to_tall.py. Prints many small tables.
Usage: python -I 03_profile.py <parquet_dir> <mrf.csv>
"""
import sys, duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
pd.set_option('display.max_colwidth', 120); pd.set_option('display.max_rows', 200)
pq, src = sys.argv[1], sys.argv[2]
con = duckdb.connect()
con.execute(f"CREATE VIEW items AS SELECT * FROM '{pq}/items.parquet'")
con.execute(f"CREATE VIEW rates AS SELECT * FROM '{pq}/rates.parquet'")

def show(title, sql):
    print(f"\n### {title}\n" + con.execute(sql).df().to_string(index=False))

N = con.execute("SELECT count(*) FROM items").fetchall()[0][0]
print('items', N)

# ---------------- codes ----------------
show('code type by slot', """
SELECT slot, typ, count(*) n FROM (
  SELECT 1 slot, code_1_type typ FROM items UNION ALL SELECT 2, code_2_type FROM items
  UNION ALL SELECT 3, code_3_type FROM items UNION ALL SELECT 4, code_4_type FROM items)
GROUP BY ALL ORDER BY slot, n DESC""")
show('code type combos per row', """
SELECT concat_ws('+', code_1_type, code_2_type, code_3_type, code_4_type) combo, count(*) n,
       round(100.0*count(*)/sum(count(*)) over (),1) pct
FROM items GROUP BY 1 ORDER BY n DESC""")
show('rows by presence of a standard (non-CDM/LOCAL/RC) code', """
WITH t AS (SELECT item_id, list_filter([code_1_type,code_2_type,code_3_type,code_4_type], lambda x: x IS NOT NULL) types FROM items)
SELECT CASE WHEN len(types)=0 THEN 'no code at all'
            WHEN len(list_filter(types, lambda x: x NOT IN ('CDM','LOCAL','RC')))=0 THEN 'only CDM/LOCAL/RC'
            ELSE 'has standard code' END k, count(*) n FROM t GROUP BY 1""")
show('code type vs code pattern (all slots)', """
WITH c AS (
  SELECT code_1 code, code_1_type typ FROM items UNION ALL SELECT code_2, code_2_type FROM items
  UNION ALL SELECT code_3, code_3_type FROM items UNION ALL SELECT code_4, code_4_type FROM items)
SELECT typ,
  CASE WHEN regexp_full_match(code,'[0-9]{5}') THEN 'NNNNN'
       WHEN regexp_full_match(code,'[0-9]{4}[A-Z]') THEN 'NNNNA (Cat II/III/PLA)'
       WHEN regexp_full_match(code,'[A-V][0-9]{4}') THEN 'ANNNN (HCPCS II)'
       WHEN regexp_full_match(code,'MS-[0-9]{1,3}') THEN 'MS-NNN'
       WHEN regexp_full_match(code,'APR-.*') THEN 'APR-...'
       WHEN regexp_full_match(code,'[0-9]{11}') THEN '11 digits'
       WHEN regexp_full_match(code,'[0-9]{3}') THEN '3 digits'
       WHEN regexp_full_match(code,'[0-9]{4}') THEN '4 digits'
       WHEN regexp_full_match(code,'[0-9]+') THEN 'digits(other len)'
       ELSE 'other' END pat,
  count(*) n, min(code) ex_min, max(code) ex_max
FROM c WHERE typ IS NOT NULL GROUP BY ALL ORDER BY typ, n DESC""")
show('CPT-typed codes that look like HCPCS Level II', """
WITH c AS (SELECT code_1 code, code_1_type typ FROM items UNION ALL SELECT code_2, code_2_type FROM items
  UNION ALL SELECT code_3, code_3_type FROM items UNION ALL SELECT code_4, code_4_type FROM items)
SELECT count(*) n, count(DISTINCT code) distinct_codes, list(DISTINCT code)[1:15] examples
FROM c WHERE typ='CPT' AND regexp_full_match(code,'[A-V][0-9]{4}')""")
show('HCPCS-typed codes that look like CPT', """
WITH c AS (SELECT code_1 code, code_1_type typ FROM items UNION ALL SELECT code_2, code_2_type FROM items
  UNION ALL SELECT code_3, code_3_type FROM items UNION ALL SELECT code_4, code_4_type FROM items)
SELECT count(*) n, list(DISTINCT code)[1:15] examples
FROM c WHERE typ='HCPCS' AND regexp_full_match(code,'[0-9]{4}[0-9A-Z]')""")
show('setting', "SELECT setting, count(*) n FROM items GROUP BY 1 ORDER BY n DESC")
show('billing_class', "SELECT billing_class, count(*) n FROM items GROUP BY 1 ORDER BY n DESC")
show('setting x primary code type', """
SELECT code_1_type, setting, count(*) n FROM items GROUP BY ALL ORDER BY code_1_type, setting""")
show('drug_type_of_measurement', """
SELECT drug_type_of_measurement, count(*) n, count(drug_unit_of_measurement) with_unit,
       min(drug_unit_of_measurement) mn, median(drug_unit_of_measurement) med, max(drug_unit_of_measurement) mx
FROM items GROUP BY 1 ORDER BY n DESC""")
show('NDC rows missing drug unit/type (cond. req. 10)', """
SELECT count(*) n FROM items WHERE 'NDC' IN (code_1_type,code_2_type,code_3_type,code_4_type)
  AND (drug_unit_of_measurement IS NULL OR drug_type_of_measurement IS NULL)""")
show('drug unit/type on rows without NDC', """
SELECT count(*) n FROM items WHERE drug_type_of_measurement IS NOT NULL
  AND NOT ('NDC' IN (code_1_type,code_2_type,code_3_type,code_4_type))""")
show('modifiers (top 25)', """
SELECT modifiers, count(*) n FROM items WHERE modifiers IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 25""")
show('modifier rows count', "SELECT count(modifiers) with_mod, count(DISTINCT modifiers) distinct_mod FROM items")
show('additional_generic_notes (distinct, top 15)', """
SELECT additional_generic_notes, count(*) n FROM items WHERE additional_generic_notes IS NOT NULL
GROUP BY 1 ORDER BY n DESC LIMIT 15""")

# ---------------- item-level prices ----------------
show('item-level price fill rates', f"""
SELECT count(gross_charge) gross, count(discounted_cash) cash, count(deidentified_min) min_, count(deidentified_max) max_,
       count(*) FILTER (WHERE gross_charge IS NULL AND discounted_cash IS NULL) neither_gross_nor_cash,
       round(100.0*count(gross_charge)/{N},1) gross_pct, round(100.0*count(discounted_cash)/{N},1) cash_pct,
       round(100.0*count(deidentified_min)/{N},1) min_pct
FROM items""")
show('gross/cash fill by code_1_type', """
SELECT code_1_type, count(*) n, count(gross_charge) gross, count(discounted_cash) cash, count(deidentified_min) has_min
FROM items GROUP BY 1 ORDER BY n DESC""")
show('cash / gross ratio distribution', """
SELECT round(discounted_cash/gross_charge,3) ratio, count(*) n FROM items
WHERE gross_charge>0 AND discounted_cash IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 10""")
show('gross charge stats', """
SELECT min(gross_charge) mn, quantile_cont(gross_charge,0.5) med, quantile_cont(gross_charge,0.99) p99, max(gross_charge) mx,
  count(*) FILTER (WHERE gross_charge<=0) le0, count(*) FILTER (WHERE gross_charge=0.01) eq001,
  count(*) FILTER (WHERE gross_charge<1) lt1, count(*) FILTER (WHERE gross_charge>=1e6) ge1m
FROM items""")
show('top gross charges', "SELECT description, code_1, code_1_type, gross_charge FROM items ORDER BY gross_charge DESC NULLS LAST LIMIT 8")
show('lowest gross charges', "SELECT description, code_1, code_1_type, gross_charge FROM items WHERE gross_charge IS NOT NULL ORDER BY gross_charge LIMIT 8")
show('min/max sanity', """
SELECT count(*) FILTER (WHERE deidentified_min > deidentified_max) min_gt_max,
       count(*) FILTER (WHERE deidentified_min = deidentified_max) min_eq_max,
       count(*) FILTER (WHERE deidentified_min <= 0) min_le0,
       count(*) FILTER (WHERE deidentified_max > gross_charge) max_gt_gross,
       count(*) FILTER (WHERE gross_charge IS NOT NULL AND deidentified_max IS NOT NULL) both_gross_max,
       count(*) FILTER (WHERE discounted_cash > gross_charge) cash_gt_gross
FROM items""")

# ---------------- duplicates ----------------
show('duplicate item keys (description+codes+setting+modifiers+billing_class)', """
SELECT count(*) groups, sum(n) rows_in_groups, max(n) max_group FROM (
 SELECT count(*) n FROM items GROUP BY description, code_1, code_1_type, code_2, code_2_type, code_3, code_3_type,
  code_4, code_4_type, setting, modifiers, billing_class, drug_unit_of_measurement, drug_type_of_measurement HAVING count(*)>1)""")
show('example duplicate group', """
WITH g AS (SELECT description, code_1, setting, count(*) n FROM items
  GROUP BY description, code_1, code_1_type, code_2, code_2_type, code_3, code_3_type, code_4, code_4_type, setting, modifiers, billing_class,
  drug_unit_of_measurement, drug_type_of_measurement
  HAVING count(*)>1 ORDER BY n DESC LIMIT 1)
SELECT i.item_id, i.description, i.code_1, i.code_1_type, i.code_2, i.code_2_type, i.setting, i.gross_charge, i.discounted_cash,
       i.deidentified_min, i.deidentified_max
FROM items i JOIN g USING (description, code_1, setting) ORDER BY item_id LIMIT 10""")
show('same CPT appearing on how many rows (code_1_type=CPT, no CDM)', """
SELECT n_rows, count(*) n_codes FROM (SELECT code_1, count(*) n_rows FROM items WHERE code_1_type='CPT' GROUP BY 1)
GROUP BY 1 ORDER BY 1 LIMIT 15""")
