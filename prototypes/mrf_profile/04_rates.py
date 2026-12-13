"""Profile payer-specific rates (rates.parquet) + dedupe analysis.
Usage: python -I 04_rates.py <parquet_dir>
"""
import sys, duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
pd.set_option('display.max_colwidth', 160); pd.set_option('display.max_rows', 300)
pq = sys.argv[1]
con = duckdb.connect()
con.execute(f"CREATE VIEW items AS SELECT * FROM '{pq}/items.parquet'")
con.execute(f"CREATE VIEW rates AS SELECT * FROM '{pq}/rates.parquet'")
KEY = ("description, code_1, code_1_type, code_2, code_2_type, code_3, code_3_type, code_4, code_4_type, "
       "setting, billing_class, modifiers, drug_unit_of_measurement, drug_type_of_measurement")
con.execute(f"""CREATE TABLE ik AS SELECT item_id, dense_rank() OVER (ORDER BY {KEY}) item_key FROM items""")

def show(title, sql):
    print(f"\n### {title}\n" + con.execute(sql).df().to_string(index=False), flush=True)

T = con.execute("SELECT count(*) FROM rates").fetchall()[0][0]
CELLS = 86885 * 92
print('tall rows', T, 'possible item x plan cells', CELLS)

show('fill rates per field (share of tall rows; share of all item x plan cells)', f"""
UNPIVOT (SELECT count(negotiated_dollar) negotiated_dollar, count(negotiated_percentage) negotiated_percentage,
  count(negotiated_algorithm) negotiated_algorithm, count(methodology) methodology, count(median_amount) median_amount,
  count(p10_amount) p10_amount, count(p90_amount) p90_amount, count(allowed_count) allowed_count,
  count(additional_payer_notes) additional_payer_notes FROM rates)
ON COLUMNS(*) INTO NAME field VALUE n
""")
show('price expression patterns (which of dollar/pct/algo present)', f"""
SELECT (negotiated_dollar IS NOT NULL)::INT d, (negotiated_percentage IS NOT NULL)::INT p, (negotiated_algorithm IS NOT NULL)::INT a,
  (median_amount IS NOT NULL)::INT med, (allowed_count IS NOT NULL)::INT cnt, count(*) n, round(100.0*count(*)/{T},2) pct
FROM rates GROUP BY ALL ORDER BY n DESC""")
show('methodology distribution', f"""
SELECT methodology, count(*) n, round(100.0*count(*)/{T},2) pct, count(negotiated_dollar) with_dollar,
  count(negotiated_percentage) with_pct, count(negotiated_algorithm) with_algo, count(median_amount) with_median
FROM rates GROUP BY 1 ORDER BY n DESC""")
show('methodology x primary code type', """
SELECT i.code_1_type, r.methodology, count(*) n FROM rates r JOIN items i USING(item_id) GROUP BY ALL ORDER BY 1, n DESC""")
show('allowed_count values (top 20)', """
SELECT allowed_count, count(*) n FROM rates WHERE allowed_count IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 20""")
show('allowed_count value classes', """
SELECT CASE WHEN allowed_count='0' THEN '0' WHEN lower(allowed_count)='1 through 10' THEN '1 through 10'
            WHEN regexp_full_match(allowed_count,'[0-9]+') AND allowed_count::BIGINT>=11 THEN '>=11 integer'
            ELSE 'INVALID: '||allowed_count END cls, count(*) n FROM rates WHERE allowed_count IS NOT NULL GROUP BY 1 ORDER BY n DESC""")
show('conditional requirement checks', """
SELECT
 count(*) FILTER (WHERE (negotiated_percentage IS NOT NULL OR negotiated_algorithm IS NOT NULL)) pct_or_algo,
 count(*) FILTER (WHERE (negotiated_percentage IS NOT NULL OR negotiated_algorithm IS NOT NULL) AND allowed_count IS NULL) r7_missing_count,
 count(*) FILTER (WHERE (negotiated_percentage IS NOT NULL OR negotiated_algorithm IS NOT NULL) AND coalesce(allowed_count,'')<>'0'
                  AND (median_amount IS NULL OR p10_amount IS NULL OR p90_amount IS NULL)) r8_missing_percentiles,
 count(*) FILTER (WHERE allowed_count='0' AND additional_payer_notes IS NULL) r9_count0_no_note,
 count(*) FILTER (WHERE methodology='other' AND additional_payer_notes IS NULL) r4_other_no_note,
 count(*) FILTER (WHERE (negotiated_dollar IS NOT NULL OR negotiated_percentage IS NOT NULL OR negotiated_algorithm IS NOT NULL) AND methodology IS NULL) r1_no_methodology,
 count(*) FILTER (WHERE methodology IS NOT NULL AND negotiated_dollar IS NULL AND negotiated_percentage IS NULL AND negotiated_algorithm IS NULL) methodology_without_charge,
 count(*) FILTER (WHERE median_amount IS NOT NULL AND negotiated_percentage IS NULL AND negotiated_algorithm IS NULL) median_on_dollar_rows,
 count(*) FILTER (WHERE allowed_count='0' AND median_amount IS NOT NULL) count0_but_median
FROM rates""")
show('invalid methodology values', """
SELECT methodology, count(*) n FROM rates WHERE methodology NOT IN ('case rate','fee schedule','percent of total billed charges','per diem','other') GROUP BY 1""")
show('percentile sanity', """
SELECT count(*) FILTER (WHERE p10_amount > median_amount) p10_gt_med, count(*) FILTER (WHERE median_amount > p90_amount) med_gt_p90,
       count(*) FILTER (WHERE allowed_count='1 through 10' AND median_amount IS NOT NULL) small_n_with_median,
       count(*) FILTER (WHERE p10_amount = median_amount AND median_amount = p90_amount) all_equal
FROM rates""")
show('negotiated dollar stats', """
SELECT min(negotiated_dollar) mn, quantile_cont(negotiated_dollar,0.5) med, max(negotiated_dollar) mx,
  count(*) FILTER (WHERE negotiated_dollar<=0) le0, count(*) FILTER (WHERE negotiated_dollar=0.01) eq001,
  count(*) FILTER (WHERE negotiated_dollar<1) lt1, count(*) FILTER (WHERE negotiated_dollar>=999999) ge999999,
  count(*) FILTER (WHERE negotiated_dollar <> round(negotiated_dollar,2)) gt2dp
FROM rates""")
show('percentage stats', """
SELECT min(negotiated_percentage) mn, quantile_cont(negotiated_percentage,0.5) med, max(negotiated_percentage) mx,
  count(*) FILTER (WHERE negotiated_percentage<=1) le1_maybe_decimal, count(*) FILTER (WHERE negotiated_percentage>100) gt100
FROM rates""")
show('top percentage values', "SELECT negotiated_percentage, count(*) n FROM rates WHERE negotiated_percentage IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 12")
show('negotiated vs gross / min / max (row-level)', """
SELECT count(*) FILTER (WHERE r.negotiated_dollar > i.gross_charge) dollar_gt_gross,
       count(*) FILTER (WHERE i.gross_charge IS NOT NULL AND r.negotiated_dollar IS NOT NULL) dollar_and_gross,
       count(*) FILTER (WHERE r.negotiated_dollar < i.deidentified_min - 0.005) dollar_lt_rowmin,
       count(*) FILTER (WHERE r.negotiated_dollar > i.deidentified_max + 0.005) dollar_gt_rowmax,
       count(*) FILTER (WHERE r.negotiated_dollar > i.discounted_cash) dollar_gt_cash
FROM rates r JOIN items i USING(item_id)""")
show('does row min/max equal min/max of that row''s dollar values?', """
WITH m AS (SELECT item_id, min(negotiated_dollar) mn, max(negotiated_dollar) mx FROM rates GROUP BY 1)
SELECT count(*) items, count(*) FILTER (WHERE abs(i.deidentified_min - m.mn) < 0.005) min_matches,
       count(*) FILTER (WHERE abs(i.deidentified_max - m.mx) < 0.005) max_matches,
       count(*) FILTER (WHERE m.mn IS NULL) no_dollar_but_minmax
FROM items i LEFT JOIN m USING(item_id) WHERE i.deidentified_min IS NOT NULL""")
show('algorithm text: distinct count + top 15', """
SELECT negotiated_algorithm, count(*) n FROM rates WHERE negotiated_algorithm IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 15""")
show('algorithm distinct', "SELECT count(DISTINCT negotiated_algorithm) d, max(length(negotiated_algorithm)) maxlen FROM rates")
show('payer notes: distinct count + top 25', """
SELECT additional_payer_notes, count(*) n FROM rates WHERE additional_payer_notes IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 25""")
show('payer notes distinct', "SELECT count(DISTINCT additional_payer_notes) d, max(length(additional_payer_notes)) maxlen FROM rates")
show('per payer/plan coverage', """
SELECT payer_name, plan_name, count(*) rows_any, count(negotiated_dollar) dollar, count(negotiated_percentage) pct,
  count(negotiated_algorithm) algo, count(median_amount) median, count(DISTINCT item_id) items,
  mode(methodology) top_method
FROM rates GROUP BY ALL ORDER BY rows_any DESC""")

# ---------- dedupe / Cartesian-explosion analysis ----------
show('dedupe: tall rows vs distinct (item_key, payer, plan, rate fields)', f"""
WITH x AS (SELECT ik.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN ik USING(item_id))
SELECT count(*) tall_rows,
  (SELECT count(*) FROM (SELECT DISTINCT * FROM x)) distinct_rate_rows,
  (SELECT count(*) FROM (SELECT DISTINCT item_key, payer_name, plan_name FROM x)) distinct_item_plan,
  (SELECT count(DISTINCT item_key) FROM ik) distinct_items
FROM x""")
show('item x plan with >1 distinct rate (ambiguous, needs a variant id)', """
WITH x AS (SELECT DISTINCT ik.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN ik USING(item_id)),
g AS (SELECT item_key, payer_name, plan_name, count(*) n FROM x GROUP BY ALL)
SELECT n distinct_rates_per_item_plan, count(*) groups FROM g GROUP BY 1 ORDER BY 1""")
show('do the variants differ in notes/methodology? (groups with >1 rate)', """
WITH x AS (SELECT DISTINCT ik.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN ik USING(item_id)),
g AS (SELECT item_key, payer_name, plan_name, count(*) n, count(DISTINCT coalesce(additional_payer_notes,'')) notes,
       count(DISTINCT coalesce(methodology,'')) meth FROM x GROUP BY ALL HAVING count(*)>1)
SELECT (notes>1) notes_differ, (meth>1) methodology_differs, count(*) groups FROM g GROUP BY ALL""")
show('payers most affected by multiple rates per item', """
WITH x AS (SELECT DISTINCT ik.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN ik USING(item_id)),
g AS (SELECT item_key, payer_name, plan_name, count(*) n FROM x GROUP BY ALL)
SELECT payer_name, plan_name, count(*) FILTER (WHERE n>1) multi, count(*) total FROM g GROUP BY ALL ORDER BY multi DESC LIMIT 15""")
show('rows per item key distribution', """
SELECT n rows_per_item_key, count(*) item_keys FROM (SELECT item_key, count(*) n FROM ik GROUP BY 1) GROUP BY 1 ORDER BY 1""")
