# Hospital price file profiling scripts

Throwaway research scripts used to profile one real hospital price file:
Intermountain Medical Center's CMS v3.0.0 "wide" CSV (about 390 MB, last updated 8/5/2026).
The findings are written up in
`research_notes/Healthcare price transparency API landscape/intermountain_mrf_profile.md`.

These are prototypes, not production code. The source file itself is not stored in this repo.

## Setup

```bash
pip install duckdb pyarrow pandas
```

## Run order

`02_to_tall.py` is the reusable piece. It turns the wide CSV into tall Parquet files
(one row per item, payer and plan). The other scripts read those Parquet files.

```bash
python -I 02_to_tall.py path/to/standardcharges.csv out/parquet
```

| Script | What it does | Input |
|---|---|---|
| `01_structure.py` | Row and column counts, encoding, line endings, header rows | CSV, output folder |
| `02_to_tall.py` | Wide CSV to tall Parquet (items, rates, denormalized table) | CSV, output folder |
| `03_profile.py` | Payers, plans, code types, settings | Parquet folder, CSV |
| `04_rates.py` | How prices are expressed (dollars, percentages, methodologies) | Parquet folder |
| `05_checks.py` | Suspicious values and CMS rule checks | Parquet folder |
| `06_lookups.py` | Price ranges for common shoppable services | Parquet folder |
| `07_examples.py` | Small illustrative excerpts | Parquet folder |
| `08_bytes_misc.py` | Where the file's bytes go (notes, boilerplate) | CSV |
| `09_pandas_gotchas.py` | Shows parsing traps, such as lost leading zeros | CSV |
| `10_numeric_validity.py` | Checks every numeric cell parses cleanly | CSV |
