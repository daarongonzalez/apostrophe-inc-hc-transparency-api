"""Ad-hoc drill-down checks. Usage: python -I 05_checks.py <parquet_dir>"""
import sys, duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
pd.set_option('display.max_colwidth', 110); pd.set_option('display.max_rows', 300)
pq = sys.argv[1]
con = duckdb.connect()
con.execute(f"CREATE VIEW items AS SELECT * FROM '{pq}/items.parquet'")
con.execute(f"CREATE VIEW rates AS SELECT * FROM '{pq}/rates.parquet'")
def show(t, sql): print(f"\n### {t}\n" + con.execute(sql).df().to_string(index=False), flush=True)
show('610 rows with min/max but no dollar in row', """
WITH m AS (SELECT item_id, count(negotiated_dollar) nd, count(*) nr FROM rates GROUP BY 1)
SELECT i.code_1_type, i.billing_class, count(*) n, count(m.item_id) has_any_rate_row, any_value(i.description) ex, any_value(i.code_1) ex_code,
  any_value(i.deidentified_min) ex_min, any_value(i.deidentified_max) ex_max
FROM items i LEFT JOIN m USING(item_id) WHERE coalesce(m.nd,0)=0 GROUP BY ALL""")
show('CDM rows: does dollar == gross * pct/100 ?', """
SELECT count(*) n, count(*) FILTER (WHERE abs(r.negotiated_dollar - round(i.gross_charge*r.negotiated_percentage/100,2)) <= 0.011) matches,
  count(*) FILTER (WHERE abs(r.negotiated_dollar - round(i.gross_charge*r.negotiated_percentage/100,2)) > 0.011) mismatches
FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_percentage IS NOT NULL AND r.negotiated_dollar IS NOT NULL AND i.gross_charge IS NOT NULL""")
show('example mismatches', """
SELECT i.description, i.gross_charge, r.payer_name, r.plan_name, r.negotiated_percentage, r.negotiated_dollar, round(i.gross_charge*r.negotiated_percentage/100,2) calc
FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_percentage IS NOT NULL AND r.negotiated_dollar IS NOT NULL AND i.gross_charge IS NOT NULL
 AND abs(r.negotiated_dollar - round(i.gross_charge*r.negotiated_percentage/100,2)) > 0.011 LIMIT 8""")
show('pct-with-dollar rows where item has no gross (where does dollar come from?)', """
SELECT i.code_1_type, count(*) n FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_percentage IS NOT NULL AND r.negotiated_dollar IS NOT NULL AND i.gross_charge IS NULL GROUP BY 1""")
show('percent-only rows (no dollar) by code type and payer (top)', """
SELECT i.code_1_type, r.payer_name, r.plan_name, count(*) n, any_value(i.description) ex, any_value(r.negotiated_percentage) ex_pct, any_value(r.additional_payer_notes) ex_note
FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_dollar IS NULL GROUP BY ALL ORDER BY n DESC LIMIT 15""")
show('rows with negotiated dollar >= 999,999', """
SELECT i.description, i.code_1, i.code_1_type, i.gross_charge, r.payer_name, r.plan_name, r.methodology, r.negotiated_percentage, r.negotiated_dollar
FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_dollar >= 999999 ORDER BY r.negotiated_dollar DESC LIMIT 10""")
show('>= 999,999 by code type/method', """
SELECT i.code_1_type, r.methodology, count(*) n, count(DISTINCT i.code_1) codes FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_dollar >= 999999 GROUP BY ALL""")
show('percentage > 100', """
SELECT i.description, i.code_1, i.code_1_type, r.payer_name, r.plan_name, r.methodology, r.negotiated_percentage, r.negotiated_dollar, r.additional_payer_notes
FROM rates r JOIN items i USING(item_id) WHERE r.negotiated_percentage > 100 LIMIT 18""")
show('$0.01 negotiated rates by source', """
SELECT i.code_1_type, r.methodology, count(*) n, any_value(i.description) ex, any_value(i.gross_charge) ex_gross FROM rates r JOIN items i USING(item_id)
WHERE r.negotiated_dollar = 0.01 GROUP BY ALL ORDER BY n DESC""")
show('rows with no code at all', "SELECT item_id, description, setting, billing_class, modifiers, gross_charge, deidentified_min, deidentified_max FROM items WHERE code_1 IS NULL")
show('rates on no-code rows', """SELECT r.payer_name, r.plan_name, r.negotiated_percentage, r.methodology, r.allowed_count, r.additional_payer_notes
FROM rates r JOIN items i USING(item_id) WHERE i.code_1 IS NULL LIMIT 8""")
show('CPT-typed codes in "other" pattern', """
WITH c AS (SELECT code_1 code, code_1_type typ, description FROM items UNION ALL SELECT code_2, code_2_type, description FROM items)
SELECT DISTINCT code, description FROM c WHERE typ='CPT' AND NOT regexp_full_match(code,'[0-9]{5}|[0-9]{4}[A-Z]|[A-V][0-9]{4}') LIMIT 20""")
show('LOCAL rows', "SELECT description, code_1, code_1_type, setting, deidentified_min, deidentified_max FROM items WHERE code_1_type='LOCAL' LIMIT 16")
show('NDC odd formats', """SELECT code_4, description FROM items WHERE code_4_type='NDC' AND NOT regexp_full_match(code_4,'[0-9]{11}') LIMIT 12""")
show('CDM: IP vs OP twin rows identical?', """
WITH c AS (SELECT code_1, setting, gross_charge, discounted_cash, description FROM items WHERE code_1_type='CDM')
SELECT count(*) pairs, count(*) FILTER (WHERE a.gross_charge=b.gross_charge AND a.discounted_cash=b.discounted_cash) same_price
FROM c a JOIN c b ON a.code_1=b.code_1 AND a.description=b.description AND a.setting='inpatient' AND b.setting='outpatient'""")
show('CDM IP vs OP: payer rates identical?', """
WITH c AS (SELECT i.code_1, i.description, i.setting, r.payer_name, r.plan_name, r.negotiated_dollar, r.negotiated_percentage FROM rates r JOIN items i USING(item_id) WHERE i.code_1_type='CDM')
SELECT count(*) pairs, count(*) FILTER (WHERE a.negotiated_percentage IS NOT DISTINCT FROM b.negotiated_percentage) same_pct,
  count(*) FILTER (WHERE a.negotiated_dollar IS NOT DISTINCT FROM b.negotiated_dollar) same_dollar
FROM c a JOIN c b ON a.code_1=b.code_1 AND a.description=b.description AND a.payer_name=b.payer_name AND a.plan_name=b.plan_name
 AND a.setting='inpatient' AND b.setting='outpatient'""")
show('CDM code reuse: same CDM code with different descriptions', """
SELECT count(*) FROM (SELECT code_1 FROM items WHERE code_1_type='CDM' GROUP BY 1 HAVING count(DISTINCT description)>1)""")
show('CDM rows: duplicates within same setting', """
SELECT n, count(*) groups FROM (SELECT code_1, setting, count(*) n FROM items WHERE code_1_type='CDM' GROUP BY ALL) GROUP BY 1 ORDER BY 1""")
show('CPT professional vs facility', """
SELECT billing_class, code_1_type, count(*) n FROM items GROUP BY ALL ORDER BY n DESC""")
show('MS-DRG notes (LOS variants) sample', """
SELECT i.code_1, i.description, r.payer_name, r.plan_name, r.methodology, r.negotiated_dollar, r.additional_payer_notes FROM rates r JOIN items i USING(item_id)
WHERE i.code_1='MS-470' ORDER BY r.payer_name, r.plan_name, r.negotiated_dollar LIMIT 40""")
show('truly ambiguous variants (same item/plan, same notes+method, different $) example', """
WITH k AS (SELECT item_id, dense_rank() OVER (ORDER BY description, code_1, code_1_type, code_2, code_3, code_4, setting, billing_class, modifiers, drug_unit_of_measurement) item_key FROM items),
x AS (SELECT DISTINCT k.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN k USING(item_id)),
g AS (SELECT item_key, payer_name, plan_name, coalesce(additional_payer_notes,'') nt, coalesce(methodology,'') m, count(*) n, list(negotiated_dollar ORDER BY negotiated_dollar) dollars
      FROM x GROUP BY ALL HAVING count(*)>1)
SELECT i.description, i.code_1, i.code_1_type, i.setting, i.billing_class, g.payer_name, g.plan_name, g.m methodology, g.nt notes, g.dollars
FROM g JOIN (SELECT DISTINCT ON (item_key) * FROM k) kk USING(item_key) JOIN items i ON i.item_id=kk.item_id ORDER BY random() LIMIT 12""")
show('truly ambiguous count by code type', """
WITH k AS (SELECT item_id, dense_rank() OVER (ORDER BY description, code_1, code_1_type, code_2, code_3, code_4, setting, billing_class, modifiers, drug_unit_of_measurement) item_key FROM items),
x AS (SELECT DISTINCT k.item_key, r.* EXCLUDE(item_id) FROM rates r JOIN k USING(item_id)),
g AS (SELECT item_key, payer_name, plan_name, coalesce(additional_payer_notes,'') nt, coalesce(methodology,'') m, count(*) n FROM x GROUP BY ALL HAVING count(*)>1)
SELECT i.code_1_type, i.billing_class, count(*) groups FROM g JOIN (SELECT DISTINCT ON (item_key) * FROM k) kk USING(item_key) JOIN items i ON i.item_id=kk.item_id GROUP BY ALL""")
show('notes containing pipe-joined multiple notes', "SELECT count(*) FILTER (WHERE additional_payer_notes LIKE '%|%') piped, count(additional_payer_notes) total FROM rates")
show('note categories', """
SELECT CASE WHEN additional_payer_notes LIKE '%Stop-loss%' THEN 'stop-loss' WHEN additional_payer_notes LIKE '%LOS%' THEN 'LOS threshold'
 WHEN additional_payer_notes LIKE '%non-facility place of service%' THEN 'non-facility POS' WHEN additional_payer_notes LIKE '%facility place of service%' THEN 'facility POS'
 WHEN additional_payer_notes LIKE '%All Other contract terms%' THEN 'All Other contract terms + no remit' WHEN additional_payer_notes LIKE '%remittances do not itemize%' THEN 'no remit (CDM)'
 WHEN additional_payer_notes LIKE '%Zero remittances%' THEN 'zero remittances' WHEN additional_payer_notes LIKE '%modifier%' THEN 'modifier adj'
 WHEN additional_payer_notes IS NULL THEN '(null)' ELSE 'other' END cat, count(*) n FROM rates GROUP BY 1 ORDER BY n DESC""")
show('other notes sample', """SELECT additional_payer_notes, count(*) n FROM rates WHERE additional_payer_notes NOT LIKE '%Stop-loss%' AND additional_payer_notes NOT LIKE '%LOS%'
 AND additional_payer_notes NOT LIKE '%place of service%' AND additional_payer_notes NOT LIKE '%remittance%' AND additional_payer_notes NOT LIKE '%modifier%' GROUP BY 1 ORDER BY n DESC LIMIT 20""")
show('rows with median present', """SELECT i.description, i.code_1, i.code_1_type, r.payer_name, r.plan_name, r.negotiated_percentage, r.median_amount, r.p10_amount, r.p90_amount, r.allowed_count
FROM rates r JOIN items i USING(item_id) WHERE r.median_amount IS NOT NULL ORDER BY r.allowed_count DESC LIMIT 15""")
