"""Consumer-style lookups for shoppable services. Usage: python -I 06_lookups.py <parquet_dir>"""
import sys, duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
pd.set_option('display.max_colwidth', 70); pd.set_option('display.max_rows', 400)
pq = sys.argv[1]
con = duckdb.connect()
con.execute(f"CREATE VIEW items AS SELECT * FROM '{pq}/items.parquet'")
con.execute(f"CREATE VIEW rates AS SELECT * FROM '{pq}/rates.parquet'")
codes = ['70551','70553','72148','45378','80053','99213','99214','59400','59510','27447','MS-470','MS-807','MS-871','74177','93000','99283']
lst = ", ".join(f"'{c}'" for c in codes)
con.execute(f"""CREATE TABLE hit AS
SELECT c.code, i.* FROM items i, (SELECT unnest([{lst}]) code) c
WHERE c.code IN (i.code_1, i.code_2, i.code_3, i.code_4)""")
print(con.execute("""
SELECT code, code_1_type row_type, billing_class, setting, count(*) n_rows, count(DISTINCT description) n_desc, any_value(description) descr,
  min(gross_charge) gross_min, max(gross_charge) gross_max, min(discounted_cash) cash_min, max(discounted_cash) cash_max
FROM hit GROUP BY ALL ORDER BY code, row_type, billing_class, setting""").df().to_string(index=False))
print()
# payer dollar distribution: per (code, row_type, billing_class): distinct plans with a $ and stats of per-plan median $
print(con.execute("""
WITH r AS (SELECT h.code, h.code_1_type row_type, h.billing_class, r.payer_name, r.plan_name, r.negotiated_dollar, r.negotiated_percentage, r.methodology, r.additional_payer_notes
           FROM hit h JOIN rates r USING(item_id)),
p AS (SELECT code, row_type, billing_class, payer_name, plan_name, min(negotiated_dollar) dmin, max(negotiated_dollar) dmax,
        count(DISTINCT negotiated_dollar) n_distinct, bool_or(negotiated_dollar IS NOT NULL) has_dollar, mode(methodology) meth
      FROM r GROUP BY ALL)
SELECT code, row_type, billing_class, count(*) plans_any, count(*) FILTER (WHERE has_dollar) plans_with_dollar,
  count(DISTINCT payer_name) FILTER (WHERE has_dollar) payers_with_dollar,
  min(dmin) low_dollar, round(median(dmin),2) median_plan_low, max(dmax) high_dollar,
  count(*) FILTER (WHERE n_distinct>1) plans_multi_rates, mode(meth) top_method
FROM p GROUP BY ALL ORDER BY code, row_type, billing_class""").df().to_string(index=False))
