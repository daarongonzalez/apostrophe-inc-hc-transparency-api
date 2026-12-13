"""Structural profile of a CMS wide-CSV MRF: streaming, stdlib only.
Usage: python -I 01_structure.py <mrf.csv> <outdir>
"""
import csv, sys, json, collections, re

path, outdir = sys.argv[1], sys.argv[2]
csv.field_size_limit(10**9)

field_counts = collections.Counter()
rows_with_newline = 0
cells_with_newline = 0
cells_leading_trailing_ws = 0
cells_with_dollar_or_comma_numeric = 0
nonascii_cells = 0
blank_rows = 0
first_rows = []
max_cell_len = 0
dup_keys = collections.Counter()

with open(path, newline='', encoding='utf-8') as f:
    r = csv.reader(f)
    hdr1 = next(r); hdr1_vals = next(r); hdr3 = next(r)
    ncol = len(hdr3)
    for i, row in enumerate(r):
        field_counts[len(row)] += 1
        if not any(c.strip() for c in row):
            blank_rows += 1
            continue
        nl = False
        for c in row:
            if '\n' in c or '\r' in c:
                cells_with_newline += 1; nl = True
            if c and (c != c.strip()):
                cells_leading_trailing_ws += 1
            if len(c) > max_cell_len:
                max_cell_len = len(c)
            if not c.isascii():
                nonascii_cells += 1
        if nl:
            rows_with_newline += 1
        # key: description + codes + setting + modifiers + billing_class + drug unit
        key = tuple(row[:14])
        dup_keys[key] += 1
        if i < 3:
            first_rows.append(row)

dups = sum(v - 1 for v in dup_keys.values() if v > 1)
out = {
    'header_row1_len': len(hdr1), 'header_row1': hdr1[:9],
    'header_row1_nonempty': sum(1 for c in hdr1 if c.strip()),
    'header_row2_len': len(hdr1_vals), 'header_row2': hdr1_vals[:9],
    'header_row3_len': ncol,
    'header_row3_unique': len(set(hdr3)),
    'data_rows': sum(field_counts.values()),
    'field_count_distribution': dict(field_counts),
    'blank_rows': blank_rows,
    'rows_with_embedded_newlines': rows_with_newline,
    'cells_with_embedded_newlines': cells_with_newline,
    'cells_leading_trailing_ws': cells_leading_trailing_ws,
    'nonascii_cells': nonascii_cells,
    'max_cell_len': max_cell_len,
    'distinct_item_keys_first14cols': len(dup_keys),
    'duplicate_rows_on_first14cols': dups,
}
json.dump(out, open(f'{outdir}/structure.json', 'w'), indent=1)
json.dump(hdr3, open(f'{outdir}/header3.json', 'w'), indent=0)
json.dump(first_rows, open(f'{outdir}/first_rows.json', 'w'))
print(json.dumps(out, indent=1))
