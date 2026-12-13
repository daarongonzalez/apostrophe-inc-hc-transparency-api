"""Plan-level example excerpts. Usage: python -I 07_examples.py <parquet_dir>"""
import sys, duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
pd.set_option('display.max_colwidth', 90); pd.set_option('display.max_rows', 400)
pq = sys.argv[1]
con = duckdb.connect()
con.execute(f"CREATE VIEW items AS SELECT * FROM '{pq}/items.parquet'")
con.execute(f"CREATE VIEW rates AS SELECT * FROM '{pq}/rates.parquet'")
def show(t, sql): print(f"\n### {t}\n" + con.execute(sql).df().to_string(index=False), flush=True)
def plan_table(code, row_type, bc):
    show(f'{code} {row_type} {bc}: per plan', f"""
SELECT r.payer_name, r.plan_name, r.methodology, list(DISTINCT r.negotiated_dollar ORDER BY r.negotiated_dollar) dollars,
  any_value(r.negotiated_percentage) pct, list(DISTINCT r.additional_payer_notes)[1:2] notes
FROM rates r JOIN items i USING(item_id)
WHERE '{code}' IN (i.code_1,i.code_2,i.code_3,i.code_4) AND i.code_1_type='{row_type}' AND i.billing_class='{bc}'
GROUP BY ALL ORDER BY min(r.negotiated_dollar)""")
plan_table('70551', 'CPT', 'facility')
plan_table('70551', 'CPT', 'professional')
plan_table('MS-807', 'MS-DRG', 'facility')
show('union: plans with a usable $ for the code in ANY row type (of 92)', """
WITH c AS (SELECT unnest(['70551','70553','72148','45378','80053','99213','99214','59400','59510','27447','MS-470','MS-807','MS-871']) code)
SELECT c.code, count(DISTINCT r.payer_name||'|'||r.plan_name) FILTER (WHERE r.negotiated_dollar IS NOT NULL) plans_with_dollar,
  count(DISTINCT r.payer_name||'|'||r.plan_name) FILTER (WHERE i.code_1_type IN ('CPT','MS-DRG') AND r.negotiated_dollar IS NOT NULL) plans_with_code_level_dollar,
  count(DISTINCT r.payer_name) FILTER (WHERE r.negotiated_dollar IS NOT NULL) payers_with_dollar
FROM c JOIN items i ON c.code IN (i.code_1,i.code_2,i.code_3,i.code_4) JOIN rates r USING(item_id) GROUP BY 1 ORDER BY 1""")
show('percentages by plan (CDM rows): distinct values', """
SELECT r.payer_name, r.plan_name, list(DISTINCT r.negotiated_percentage ORDER BY r.negotiated_percentage) pcts, count(*) n
FROM rates r JOIN items i USING(item_id) WHERE i.code_1_type='CDM' GROUP BY ALL ORDER BY n DESC LIMIT 100""")
show('raw excerpt: one CDM row (selected columns)', """
SELECT item_id, description, code_1, code_1_type, code_2, code_2_type, code_3, code_3_type, billing_class, setting, gross_charge, discounted_cash, deidentified_min, deidentified_max
FROM items WHERE code_2='70551' AND code_1_type='CDM' LIMIT 4""")
show('raw excerpt: one CDM row SelectHealth Commercial', """
SELECT i.item_id, r.payer_name, r.plan_name, r.negotiated_dollar, r.negotiated_percentage, r.methodology, r.allowed_count, r.additional_payer_notes
FROM rates r JOIN items i USING(item_id) WHERE i.code_2='70551' AND i.code_1_type='CDM' AND r.payer_name IN ('SelectHealth','Aetna','Cigna','UHC') LIMIT 12""")
show('ER 0450 rows (where medians live)', """
SELECT i.item_id, i.description, i.code_1, i.code_1_type, i.setting, i.billing_class, count(*) n_rates, count(r.median_amount) n_median
FROM items i JOIN rates r USING(item_id) WHERE i.code_1_type='RC' GROUP BY ALL ORDER BY n_median DESC LIMIT 10""")
show('Plans with only ~10 rows: what items?', """
SELECT i.description, i.code_1, i.code_1_type, i.setting, r.negotiated_percentage, r.methodology, r.allowed_count, r.median_amount, r.additional_payer_notes
FROM rates r JOIN items i USING(item_id) WHERE r.payer_name='Aetna' AND r.plan_name='Standard'""")
