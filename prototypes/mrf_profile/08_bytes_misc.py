"""Byte attribution + misc checks. Usage: python -I 08_bytes_misc.py <mrf.csv>"""
import csv, sys, collections, json
src = sys.argv[1]
csv.field_size_limit(10**9)
bytes_by = collections.Counter(); nonascii = []; ws = []
note_bytes = collections.Counter()
with open(src, newline='', encoding='utf-8') as f:
    r = csv.reader(f); next(r); next(r); h = next(r)
    cat = []
    for c in h:
        p = c.split('|')
        if c.startswith('additional_payer_notes'): cat.append('payer_notes')
        elif c.startswith('standard_charge|') and len(p) == 4: cat.append('payer_' + p[3])
        elif len(p) == 3 and p[0] in ('median_amount', '10th_percentile', '90th_percentile', 'count'): cat.append('payer_' + p[0])
        else: cat.append('item_cols')
    for row in r:
        for c, k, hh in zip(row, cat, h):
            bytes_by[k] += len(c.encode()) + 1  # +1 for delimiter
            if k == 'payer_notes' and c: note_bytes[c] += len(c.encode())
            if c and not c.isascii(): nonascii.append((hh[:40], c[:80]))
            if c and c != c.strip(): ws.append((hh[:40], repr(c[:60])))
tot = sum(bytes_by.values())
print('approx bytes (content+delims):', tot)
for k, v in bytes_by.most_common(): print(f'{k:35s} {v/1e6:9.1f} MB {100*v/tot:5.1f}%')
print('top notes by bytes:')
for k, v in note_bytes.most_common(3): print(f'  {v/1e6:.1f} MB  {k[:120]}')
print('nonascii:', nonascii[:10]); print('whitespace:', ws[:10])
# NPI Luhn check (prefix 80840)
npi = '1043220650'
digits = '80840' + npi[:-1]
s = 0
for i, d in enumerate(reversed(digits)):
    d = int(d)
    if i % 2 == 0:
        d *= 2
        if d > 9: d -= 9
    s += d
print('NPI check digit expected', (10 - s % 10) % 10, 'actual', npi[-1])
