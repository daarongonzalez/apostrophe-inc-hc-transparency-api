"""Check every non-empty numeric cell parses as a plain positive number. Usage: python -I 10_numeric_validity.py <mrf.csv>"""
import csv, sys, re, collections
csv.field_size_limit(10**9)
NUM = re.compile(r'^\d+(\.\d+)?$')
bad = collections.Counter(); ex = {}; decimals = collections.Counter(); total = collections.Counter()
with open(sys.argv[1], newline='', encoding='utf-8') as f:
    r = csv.reader(f); next(r); next(r); h = next(r)
    idx = {}
    for i, c in enumerate(h):
        p = c.split('|')
        if c in ('standard_charge|gross', 'standard_charge|discounted_cash', 'standard_charge|min', 'standard_charge|max', 'drug_unit_of_measurement'):
            idx[i] = c
        elif c.startswith('standard_charge|') and p[-1] in ('negotiated_dollar', 'negotiated_percentage'):
            idx[i] = p[-1]
        elif p[0] in ('median_amount', '10th_percentile', '90th_percentile'):
            idx[i] = p[0]
    for row in r:
        for i, k in idx.items():
            v = row[i]
            if not v: continue
            total[k] += 1
            if not NUM.match(v.strip()) or float(v) <= 0:
                bad[k] += 1; ex.setdefault(k, v)
            elif '.' in v:
                decimals[(k, len(v.split('.')[1]))] += 1
print('non-empty numeric cells:', dict(total))
print('invalid (non-numeric, $, commas, <=0):', dict(bad), ex)
print('decimal places:', sorted(decimals.items()))
