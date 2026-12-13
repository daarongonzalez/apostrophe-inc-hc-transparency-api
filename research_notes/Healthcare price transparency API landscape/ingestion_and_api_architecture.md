# Engineering architecture for collecting, normalizing, storing and serving US healthcare price transparency data (hospital MRFs and payer TiC files), as of December 2026

Research notes for the architecture options brief. Researched 2026-12-13.

**How these notes were gathered, and what limited them.** Most of the hard numbers come from open-source projects on GitHub, because their pipelines and logs are public and could be read directly. The most useful were RateCommons, the Moqri Lab hospital catalog, Hospital Ledger, AccessMRF, mrfparse, hpt-parser-rs, nathansutton/hospital-price-transparency, the CMS repos, and EndurantDevs. In this session, turquoise.health, serifhealth.com and dolthub.com could not be fetched directly: the hosts are blocked by the session's network allowlist. Facts from those companies therefore come from web-search summaries of their pages and should be spot-checked before publication. The web-search budget ran out before I could search for Turquoise SSP details, payer-name normalization literature, the CMS shoppable-services list, and embedding-based CPT search; these are listed as gaps. Where I computed a number myself (for example, from the Moqri catalog CSV) or estimated one, it is labeled **[computed]** or **[estimate]**, with the assumptions given.

---

## 1. Scale: how much data is there?

### Takeaway
Hospital MRFs are a small-data problem. The full national snapshot is roughly 0.8–1.1 TB of raw files, median about 32 MB, with a long tail up to about 37 GB. After normalization it is on the order of 1 billion or more payer/plan rate rows, which fit in about 13–40 GB of Parquet. Payer TiC is a big-data problem: raw volume was about 1 PB per month industry-wide, and UnitedHealthcare alone serves about 94 TB of gzip, roughly 2 PB of JSON. Most of it is duplication, though. Deduplication shrinks it 19–48x at the fact level, and an entire national payer's deduplicated release fits in tens of GB (for example, UHC at 2.59B rate facts in 78 GB).

### Cited Findings

**Hospital MRFs: universe and file sizes**
- 6,166 active Medicare-certified hospitals (CMS Provider of Services, Q3 2026). 5,845 of them are covered by the HPT rule; 321 are exempt (federal hospitals and some state psychiatric hospitals). — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)
- **[computed]** From the Moqri Lab `catalog.csv` (crawl dated 2026-12-07; one row per hospital × price file, 6,423 rows):
  - 4,975 distinct MRF URLs covering 4,994 CCNs.
  - `cms-hpt.txt` was found for 4,999 CCNs.
  - File formats: CSV 3,071, JSON 1,036, ZIP 480, unknown 346, HTML 27, XLSX 14, XLS 1.
  - 3,615 files have a known size (from HEAD or Content-Length). Together they total about **780 GB**: median 32.4 MB, mean 221 MB, p90 450 MB, p99 3.3 GB, max 36.8 GB (the University of Kansas Hospital CSV; University of Utah's CSV is 33.7 GB).
  - 1,143 files are over 100 MB, 156 are over 1 GB, and 9 are over 5 GB. CSV accounts for 632 GB of the 780 GB, JSON for 131 GB, and ZIP (compressed) for 17 GB.
  - — [Moqri-Lab/hospitals data/catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **[estimate]** Scaling the 221 MB mean to all ~4,975 URLs gives about 1.1 TB per full national raw snapshot. Assumption: the files with unknown size are distributed like the files with known size.
- **[computed]** Change rate: 3,959 files report Last-Modified, and 558 of them were modified in November 2026, which is about 14% per month. The monthly counts for Sep–Nov 2026 were 414, 466 and 558. — [Moqri catalog](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- Hospital Ledger reports downloading and parsing "~5.8 GB gzipped (originally ~107 GB raw)" of hospital MRF data. The project covers 5,426 hospitals, and 3,985 of 4,625 CMS-required hospitals have a verified live MRF (86.2%). — [barkleesanders/hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)

**Hospital MRFs: row counts**
- RateCommons parsed 3,219 hospital files (from 3,516 discovered). The result was **895M payer/plan rate rows**, restricted to CPT, HCPCS, MS-DRG, APR-DRG and APC codes with duplicate items collapsed. Stored as 4,096 Parquet files bucketed by md5(code)[:3], it comes to **12.8 GB** (largest file 15 MB). The release covers 3,155 hospitals (2,452 with a CCN) and 299k distinct codes, and was built with a map step of 30 min on 48 runners and a reduce step of 20 min on 32. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Hospital Ledger counts 147.1M payer-negotiated rate cells across 2,923 hospitals with payer rows, and 87.7M "standardized price rows" across 5,582 hospital previews. — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)
- DoltHub's community-built V4 hospital database (data from Q3 2023, 1,000+ hospitals) had "330M+ rows", and DoltHub recommended an OLAP tool such as DuckDB for analysis. Another DoltHub post refers to "400M rows". The two figures conflict somewhat. — [DoltHub: How to use our hospital price database](https://dolthub.com/blog/2023-06-28-how-not-to-hpt); [DoltHub: 400 hospitals](https://dolthub.com/blog/2023-05-24-400-hospitals); [DoltHub: State of HPT data (2025)](https://www.dolthub.com/blog/2025-01-28-state-of-hospital-price-transparency-data/)
- DoltHub database sizes, as reported via search: `hospital-price-transparency` 20.6 GB and `transparency-in-pricing` 112 GB (both Dolt, versioned row store). The first 2021 database was 19.4 GB. — [DoltHub repositories listing](https://www.dolthub.com/repositories/dolthub); [DoltHub 2022 retrospective](https://dolthub.com/blog/2022-04-22-hospital-price-transparency-retrospective)

**Payer TiC: raw volume**
- Turquoise: "insurance companies are posting in total about a petabyte per month of price data". Normalizing the overly hierarchical structure and storing repeated data once gave an "85% reduction in size", leaving "a few tens of terabytes of compressed information" for US commercial prices. Tables of contents list 45,000+ entries. — [Turquoise blog: A petabyte of health insurance prices per month](https://blog.turquoise.health/a-petabyte-of-health-insurance-rates-a-month/) (2023; via search summary); [HN discussion](https://news.ycombinator.com/item?id=36685350)
- By mid-July 2022 Turquoise had downloaded "more than 700,000 unique files or about half a petabyte", and expected the total to be 1–3 PB. — [NPR via GPB, July 2022](https://www.gpb.org/news/shots-health-news/2022/07/27/health-insurance-prices-for-care-are-now-out-there-finding-them)
- mrfparse README: "Each payer's MRF dataset is tens to hundreds of terabytes of data and is updated monthly. No monthly deltas are available and individual JSON documents can be over 1TB in size." — [danielchalef/mrfparse](https://github.com/danielchalef/mrfparse)
- A Databricks session describes payer MRFs as "hundreds of terabytes of information per month". — [Databricks event page](https://events.databricks.com/202303-AMER-VE-Building-a-Lakehouse-for-Healthcare)
- RateCommons measured payer volumes per payer in October–November 2026:
  - **UHC**: 7,316 in-network files, **93.8 TB gzip**, mostly ~15 GB files (4,558 UMR files of ~14.9 GB). Full parsing would be "~2 PB of JSON".
  - **Aetna**: about 8 TB gzip, about 72 TB of JSON, about 19.5 GB of JSON per file.
  - **Cigna**: about 0.5 TB of JSON. Its national OAP file is 1.59 GB gzip and 34.7 GB of JSON (21.8:1).
  - **BCBS BlueCard**: one file per Blue plan network covers the country. That is 113 networks of 56 Blue plans, 0.12 TB in total.
  - **Anthem**: the index is 11.4 GB of gzip on one JSON line, with 43.1M location references. It points to 708 distinct own-network files (~0.8 TB).
  - — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Compression ratios of raw TiC JSON under gzip: 21.8:1 (Cigna OAP), 19.7:1 (UHC P3, 306 GB of JSON), 18.7:1 (UHC P3 on Kaggle). — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

**Payer TiC: how many rates, and what deduplication does**
- Cigna, October 2026: 124 files, **1,928,514,784 negotiated rates** in 30.3M billing-code records and 1.24M provider references. Parsing took 17.6 runner-hours. Cigna's serving pack holds 400,911,894 rate rows in 8.1 GB. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Aetna wave 1 (143 largest files): 3.29 TB of JSON and 261 GB of gzip containing **5,043,986,639 negotiated rates**. These became 4.62B map fact rows and then **242,692,818 distinct facts (19x)**, 17.6 GB reduced. Wave 2 (304 files): 6.08B rows became **127,100,097 distinct facts (48x)**, 9.1 GB. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- UHC merged release (2026-10): 6,159 files, **2.59B rate facts, 78 GB**. Near-duplicate structure:
  - Exact whole-file deduplication saves only 4 TB of 93.8 TB.
  - Two "0L" Choice Plus files (~297 GB of JSON each) had 521.3M and 518.9M distinct facts, of which 518.8M were shared.
  - Small product files are 68–99% contained in a bigger file.
  - — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Turquoise: 7.4B+ institutional rates loaded "for all major payers and any regional payer in the top five of covered lives in each state". An older tracker cited 2.8B in-network negotiated price objects. Its Consumer Pricing API lists 8.8M prices. Turquoise does not reconcile these scopes. — [Turquoise: Rate Sense payer data](https://turquoise.health/resources/blog/rate-sense-got-an-infusion-of-payer-data); [Turquoise real-time payer rates tracker](https://turquoise.health/resources/blog/turquoise-health-real-time-payer-rates-tracker); [Turquoise API docs](https://turquoise.health/api/docs/)
- Serif Health: "350+ billion rates processed", covering 200+ payers and 600+ networks. Serif filters out "zombie rates" using claims validation. — [Serif coverage & methodology](https://www.serifhealth.com/platform/data/coverage-and-methodology) (via search summary)
- A Payerset co-founder describes the data as "trillions of rows of data strewn all over the internet", and notes that one payer file can hold billions of rows. — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/payerset-launches-ai-powered-research-assistant-turn-price-transparency)
- Many TiC rates are for providers who do not, and sometimes cannot, provide the service. — [Peterson-KFF Health System Tracker](https://www.healthsystemtracker.org/brief/challenges-with-effective-price-transparency-analyses/)

### Inferences
- "Rows" means very different things across sources:
  - raw negotiated_price objects (Cigna 1.93B; Aetna wave 1 5.04B);
  - content-hashed distinct facts of code × provider set × price (UHC 2.59B; Aetna waves 242.7M and 127.1M);
  - rows expanded to NPI or provider level (Aetna wave 1 exploded to 2.48B provider-set → list rows; the BCBS pack has 1.03B group–NPI rows).
  
  The brief should define its unit explicitly. For an API, the natural unit is a deduplicated fact keyed by (payer, network, code, modifier, provider group/TIN, price terms), with provider expansion done at query time.
- **[estimate]** National hospital normalized volume: about 1–3B payer/plan rate rows once revenue codes, NDC and local codes are included. This extrapolates RateCommons' 895M rows from about 3,200 files (major code types only, duplicates collapsed) to about 5,000 files. At RateCommons' ~14 bytes/row in Parquet, that is about 15–45 GB.
- **[estimate]** For a national TiC footprint, Turquoise's "few tens of TB compressed" is an upper anchor. RateCommons' per-payer releases (UHC 78 GB for 2.59B facts; Cigna pack 8.1 GB) suggest a carefully deduplicated big-5 + Blues dataset sits in the low single-digit TB range, excluding NPI-expanded serving copies.

### Gaps
- I found no single published, authoritative total row count for all US hospital MRFs. Turquoise's, Serif's and DoltHub's current pages could not be fetched.
- I found no published Serif storage size or deduplication ratio. The "350B processed" figure is a pre-dedup count.
- Payerset's actual row counts and pipeline compute are not published beyond "trillions of rows".

---

## 2. Collection: crawler design for ~6,000 hospital sites (and payer indexes)

### Takeaway
Plain HTTP is enough for most hospitals. Discovery starts from `cms-hpt.txt` (required since January 2024) and is seeded from open catalogs. Change detection uses HEAD (Last-Modified, Content-Length, ETag) plus a content hash, and every version is stored in object storage keyed by hash. The hard parts are:
- about 10–15% of sites refuse automated access (403/202 challenges, TLS errors, captchas);
- non-US or cloud IP ranges get dropped;
- signed or expiring URLs;
- vendor-hosted portals that need GETs because HEAD is refused.

Published projects choose not to bypass bot protection. They fall back to Internet Archive or Common Crawl copies, or flag the hospital as non-compliant. For TiC, the crawler's job is archiving index (ToC) files daily and fingerprinting the huge in-network files before deciding what to download.

### Cited Findings

**Discovery**
- CMS requires each hospital to post a `cms-hpt.txt` file at its website root. The file lists location name, source page URL, MRF URL, contact name and contact email, and has been required since January 2024 for automated discovery (45 CFR 180.50). — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals); [CMS HPT repo](https://github.com/CMSgov/hospital-price-transparency)
- No official source lists hospital websites. Moqri Lab builds domains from:
  - health-system rules;
  - Wikidata P856 official websites (CC0);
  - OpenStreetMap `website` tags (ODbL), matched within 25 km of the ZIP;
  - TPAFS/DoltHub link lists (CC BY-SA 4.0) and nathansutton's list (Apache-2.0);
  - inferred domains, verified against the home page address.
  
  A domain counts only if its `cms-hpt.txt` loads and a `location-name` matches the CMS hospital. Claude-reviewed matches receive confidence 85. — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)
- **[computed]** Access problems in Moqri's December 2026 crawl:
  - 565 sites refused automated access with HTTP 403, and 107 with HTTP 202 (challenge pages);
  - 236 had no `cms-hpt.txt` (404), 65 had TLS certificate errors, 55 returned a web page instead of a text file, 35 timed out, and 14 failed to connect;
  - 85+ `cms-hpt.txt` files came from Internet Archive copies;
  - match status "blocked" for 676 rows.
  
  For MRF URLs, HEAD was refused for 437 files and needed a ranged GET of the first byte; 831 of 4,975 URLs carry query strings, and 161 look signed (sig/token/expires/x-amz). The URLs sit on 1,435 distinct hosts. Vendors concentrate many hospitals: apps.para-hcfs.com 308, an Azure blob account 284, edge.sitecorecloud.io 214, hospitalpricedisclosure.com 197, claraprice 98, Hyve 97, Craneware 90. — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- Moqri's policy: when a live site refuses automated access, it uses the latest public archive copy (Internet Archive or Common Crawl), dated and linked, and "bot protection is never bypassed". The refusal is recorded as an access issue because CMS requires the file for automated discovery. Price-file metadata comes from HEAD without downloading, plus `last_updated_on` read from the first 16 KB. A GitHub Action runs the crawl weekly. — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)
- Hospital Ledger seeds from 7,191 TPAFS MRF URLs, probes liveness with async HTTP at concurrency 12 (~10–15 min), runs a rediscovery crawler for dead URLs, and runs a daily "wave" that "probes the MRF seed set, reparses what changed, validates, and publishes" to R2. — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)

**Egress location and IP reputation matter**
- Hospital Ledger routes fetches through a Cloudflare Worker pinned to US-East. From the default Paris POP, "small US hospitals drop it (522)". Even from US-East, some hosts block Cloudflare IPs:
  - SiteGround `sgcaptcha` challenges;
  - WP Engine "Site is not available";
  - Akamai "Access Denied";
  - origin certificate failures (Workers always verify TLS).
  
  The edge and a US laptop reached about the same numbers of hosts (129 vs 131, and 137 vs 134, out of 300). — [hospital-ledger ops/edge-fetch.md](https://github.com/barkleesanders/hospital-ledger/blob/main/ops/edge-fetch.md)
- Payer side: Cigna's CloudFront returned 403 "configured to block access from your country" to a European Kaggle worker. Aetna's host resolved to 127.0.0.1 there. RateCommons therefore routes workers "by what they can reach": UHC on Kaggle, Cigna and Aetna on US GitHub runners. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

**Versioning, provenance and history**
- nathansutton/hospital-price-transparency uses git-scraping, committing normalized JSONL per hospital (`data/{STATE}/{CCN}.jsonl`) so git history acts as a Type-2 slowly changing dimension. Daily GitHub Actions validate URLs. Its rationale: hospital files are ephemeral and "there's no official archive". — [nathansutton/hospital-price-transparency](https://github.com/nathansutton/hospital-price-transparency)
- RateCommons archives each payer's raw index files daily, storing only changes. It stores history as changes with `valid_from`/`valid_to` ("an unchanged fact writes nothing"), and fact IDs are content hashes (xxh3-128 of a canonical encoding). — [RateCommons README](https://github.com/Harshu-Pande/ratecommons)

**TiC-specific download tricks**
- UHC files are single-member gzip, so the gzip trailer's CRC32 + ISIZE fingerprints the whole decompressed file. Reading it takes only a range request on the last bytes. That found 6,269 distinct fingerprints among 6,824 files, so whole-file duplicates exist (one file ×47, another ×30). The plan is to fingerprint and cluster first, then parse one representative per cluster. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Downloading whole files beats streaming. Eight parallel 64 MB range windows reached 255–281 MB/s on a GitHub runner, about 2.5x a single stream. Parallel decompression did not pay off, so the plan became: whole-file download, one decompression thread per file, several files per machine. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- BCBS in-network files are on CloudFront, "signed about a month". The same file name is listed by every Blue plan under its own subdomain, so files are keyed by name and fetched once. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Serif indexes payers in two stages: parse the CMS-defined Table of Contents, then group MRFs into networks. It writes compatibility shims for malformed JSON and cron-based shims for payers that post on shifting dates. Some endpoints return HTTP 200 for missing files, so Serif checks that the body is valid JSON and tries other dates. Provider-reference `location` URLs often 404 or time out. — [Serif: Indexing MRFs](https://www.serifhealth.com/blog/keeping-our-network-library-up-to-date-indexing-mrfs); [Serif: Learnings from MRF Land](https://www.serifhealth.com/blog/learnings-from-mrf-land) (via search summary)

**LLMs in the crawler loop**
- nathansutton's scraper is "self-healing" with Claude, in five steps: detect (daily validation finds broken URLs and parse failures), diagnose (group by error pattern), fix (Claude finds the new URL or adapts the parser), validate (test before merging), deploy (PR). — [nathansutton/hospital-price-transparency](https://github.com/nathansutton/hospital-price-transparency)

### Inferences
- **Headless browser vs plain HTTP.** Every open project surveyed works with plain HTTP (httpx/curl) plus HEAD and ranged-GET probing. None reports needing Playwright for downloads; JavaScript "download buttons" are handled by finding the underlying URL, which `cms-hpt.txt` now exposes. Recommendation: plain async HTTP (Python httpx, Go, or Rust reqwest), with headless Chromium kept as a manual or rare fallback for URL discovery only. Do not use it to defeat challenges.
- **Legal-friendly posture**, following Moqri and Hospital Ledger:
  - an identifying User-Agent with contact information;
  - per-host concurrency of 1–2, essential because 1,435 hosts concentrate onto a few vendors;
  - conditional requests;
  - no captcha or challenge bypassing;
  - public-archive fallback, with the refusal recorded as a compliance signal.
- **Change detection ladder:** (1) re-read `cms-hpt.txt`; (2) HEAD for ETag, Last-Modified and Content-Length; (3) a ranged read of the first 16 KB for `last_updated_on` and version; (4) full download, sha256, compare. Store raw bytes in R2/S3 at `raw/{sha256}`, with a manifest row of (CCN, URL, fetched_at, HTTP metadata, sha256, size, parse status) in Postgres. This keeps every version cheaply. **[estimate]** At ~14%/month churn on ~1.1 TB, that is ~150 GB/month of new raw bytes before compression.
- Run the crawler from US egress, ideally residential-like cloud regions or a VM rather than Cloudflare or other CDN IP ranges.

### Gaps
- I found no published measurement of how many hospital MRFs require JavaScript execution, as opposed to an indirect link, to download.
- I found no legal analysis specific to scraping hospital MRFs. The files are mandated to be public and machine-readable, but site terms and anti-bot measures vary.

---

## 3. Parsing: streaming huge JSON, CSV wide-to-tall, Excel, schema detection, validators, LLM mapping

### Takeaway
Hospital files can be handled by streaming CSV/JSON parsers on a single machine. A Rust parser converts a 2.5 GB wide CSV in 4.5 s at 62 MB RSS. TiC files need a compiled streaming parser (Rust or Go), because Python's ijson-class throughput, about 10–13 MB/s of JSON, is 20–25x too slow at this scale. The CMS hpt-validator (TypeScript) supports v2.1, v2.2 and v3.0 and is useful as a quality-flagging sidecar, but it should not be a gate: real files are messy, and the leading parsers are lenient. Several projects use LLMs for repair and matching, but I found no published accuracy benchmark for LLM-based schema mapping.

### Cited Findings

**Hospital MRF formats and versions**
- The CMS v3.0 data dictionary implements the CY2026 OPPS/ASC final rule: effective January 1, 2026, with enforcement from April 1, 2026. CSV may use a "tall" or "wide" layout (wide has `standard_charge | [payer_name] | [plan_name] | ...` headers); JSON follows a schema. — [CMS HPT CSV data dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- v3.0 fields include:
  - `drug_unit_of_measurement`;
  - `standard_charge | gross` and `standard_charge | discounted_cash`;
  - negotiated dollar, percentage and algorithm;
  - `median_amount`, `10th_percentile`, `90th_percentile`, and `count` (allowed values "0", "1 through 10", or integers ≥11). These are required when the negotiated charge is a percentage or algorithm.
  
  Other rules: "LOCAL" code type is allowed; M/D/YYYY dates are accepted alongside ISO 8601. — [CMS HPT CSV data dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- The CMS validator CLI (`@cmsgov/hpt-validator-cli`, Node 20) validates against "v2.1", "v2.2" and "v3.0". It auto-detects .csv, .json and .gz, outputs table or JSON errors and alerts, and has an error limit (default 1000) because "the CLI tool will run out of memory due to the amount of errors". One example alert reads "Nine 9s used for estimated amount". — [CMSgov/hpt-validator-cli](https://github.com/CMSgov/hpt-validator-cli); [CMSgov/hpt-validator](https://github.com/CMSgov/hpt-validator)
- A Rust port of the validator exists (hpt-validator-rs and hpt-validator-cli-rs). — [digitalashes/hpt-parser-rs README](https://github.com/digitalashes/hpt-parser-rs)
- hpt-parser-rs reads CSV (tall and wide) and JSON from data dictionary 2.0.0 to 3.0.0, producing one flat record per charge item × payer/plan. In its benchmark, a 2.5 GB wide CSV (2.2M records) became Parquet in 4.5 s with 62 MB RSS. It is lenient by design: "a value that does not parse never fails the run". It reads straight from .zip and .gz, and does not validate. — [digitalashes/hpt-parser-rs](https://github.com/digitalashes/hpt-parser-rs)
- RateCommons parsed 3,227 of 3,516 discovered hospital files: JSON v2/v3, tall and wide CSV, and zips, with BOM and cp1252 handled. 191 URLs returned 404, 31 were HTML pages, and ~80 failed to parse. In "CSV report JSONs", the header sits under `header`; 626 files had no name or state until read from there. Mercy publishes a 4 GB tall CSV inside a zip. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- nathansutton uses a strategy and factory pattern: `cms_json_scraper`, `cms_csv_scraper`, `cms_xlsx_scraper` and a registry, with Pydantic models. — [nathansutton/hospital-price-transparency](https://github.com/nathansutton/hospital-price-transparency)
- About 75% of hospital files pass the CMS validator as of October 2025. This is a vendor-cited figure; passing says nothing about whether prices are correct. — [Sylk Health](https://sylkhealth.com/blog/articles/price-transparency-compliance-rates) (via search summary). GAO found CMS has not assessed whether hospital MRFs are complete and accurate. — [GAO-25-106995](https://files.gao.gov/reports/GAO-25-106995/index.html)

**TiC parsing throughput (published measurements)**
- Python parser v0 ran at about 10–13 MB/s of JSON after caching. That was adequate for Cigna (~0.5 TB of JSON) but not for Aetna (~72 TB) or UHC. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- RateCommons Rust core, experiment E7 on Cigna's 34.7 GB JSON:
  - zlib-rs inflated at 1.9 GB/s on one core (faster than rapidgzip);
  - the byte-level splitter ran at 0.69 GB/s;
  - splitting plus a naive serde_json `Value` parse on 3 threads ran at 0.30 GB/s (117 s), against 2,850 s for Python, about 24x faster;
  - in production, about 0.25 GB/s of JSON per 4-vCPU runner.
  
  Their conclusion: "decompression is not a bottleneck anywhere; the parser is". Profiling-driven speedups (mimalloc, Fx hashing) cut instructions 24%. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Memory pitfalls RateCommons hit:
  - provider sets naming about 1,800 groups exploded memory (exit 143 at 15 GB RSS), fixed by storing sets as lists of provider-list hashes;
  - one BCBS Michigan file's `code` table held 9.7 GB of bundle text in memory;
  - DuckDB GROUP BY over BLOB keys does not spill, so jobs needed hash-slicing.
  
  — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- mrfparse (Go, simdjson-go; requires AVX2 and CLMUL; **no longer maintained**) parsed the "500 shoppable services" out of an 80 GB Anthem NDJSON fileset to Parquet in under 5 minutes on a 12-core workstation at 6 GB memory. The README recommends Airflow-style orchestration of download, split and parse steps rather than the all-in-one pipeline. — [danielchalef/mrfparse](https://github.com/danielchalef/mrfparse)
- AccessMRF's tic-mrf-parser (Go) streams `curl | gunzip | json-fanout-parquet` in one pass: one row per negotiated price, plus `provider_references.parquet` and metadata. A 208 MB gzip / 3.4 GB file (18,191 records → 14.0M price rows) finishes in ~15 s at ~285 MB RSS on an M-series laptop, producing ~32 MB of zstd Parquet. — [AccessMRF/tic-mrf-parser](https://github.com/AccessMRF/tic-mrf-parser)
- Databricks wrote a custom Spark Structured Streaming source ("payer-mrf"), because a TiC file is a single JSON object that Spark cannot split and reading it "often results in Out of Memory errors". The source re-chunks top-level arrays into splittable records written to Delta. — [databricks-industry-solutions/hls-payer-mrf-sparkstreaming](https://github.com/databricks-industry-solutions/hls-payer-mrf-sparkstreaming); [Databricks blog](https://www.databricks.com/blog/2023/02/02/creating-health-plan-price-transparency-coverage-lakehouse.html)
- Serif reports that a separate team tried AWS Glue, EMR, Athena and Redshift, and that progress logging and debugging across Spark jobs is harder. Spark suited Humana's chunked files. Serif's own extractor "can run on any hardware – even a laptop". — [Serif: Learnings from MRF Land](https://www.serifhealth.com/blog/learnings-from-mrf-land); [Serif: You don't need a supercomputer](https://www.serifhealth.com/blog/you-dont-need-a-supercomputer-you-need-serif-health) (via search summary)
- Brookings (February 2026 comment) says the JSON format "stores data inefficiently and is computationally costly to parse". — [Brookings: Fiedler & Shi TiC comment](https://www.brookings.edu/wp-content/uploads/2026/02/FiedlerShiTiCComment-FINAL.pdf)
- TiC schema validation: CMS publishes a TiC JSON schema validator. Serif reported that 61% of plans tested had an in-network file passing CMS schema validation (exact Serif post not pinned down; via search summary). Of Cigna's 124 files, 122 used schema version 2.0.1 and 2 used 2.0.0. — [CMSgov/price-transparency-guide-validator](https://github.com/CMSgov/price-transparency-guide-validator); [Serif blog](https://www.serifhealth.com/blog/learnings-from-mrf-land); [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

**LLMs for mapping or repair**
- Published uses I found:
  - nathansutton: Claude repairs URLs and adapts parsers via PRs.
  - Moqri Lab: Claude reviews hospital-website matches ("matched-manual", confidence 85).
  - Hospital Ledger: Workers AI llama-3.3-70b for a site FAQ that only quotes numbers.
  - RateCommons: payer text is mapped to carrier + program by **regex**, not an LLM.
  
  — [nathansutton](https://github.com/nathansutton/hospital-price-transparency); [Moqri-Lab](https://github.com/Moqri-Lab/hospitals); [hospital-ledger](https://github.com/barkleesanders/hospital-ledger); [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Search found no study benchmarking LLM accuracy at mapping non-standard hospital files to the CMS schema. — [search result summary citing GAO and CMS RFI](https://files.gao.gov/reports/GAO-25-106995/index.html)

### Inferences
- **Recommended parser stack:**
  - **Hospital:** a Rust or Go streaming parser (hpt-parser-rs as a reference design), or Python with polars/DuckDB for CSV. Normalize wide to tall at parse time (one record per item × payer/plan × charge type). Keep raw strings next to parsed values (RateCommons stores integer ten-thousandths of a dollar plus the raw string). Record deviations as flags instead of failing the file.
  - **TiC:** Rust (serde_json or simd-json with a byte-level splitter) or Go (simdjson-go, or the AccessMRF fan-out approach). Python ijson or `jq --stream` are only for prototypes and small payers. **[estimate]** At ~0.25 GB/s of JSON per 4-vCPU worker, Aetna's ~72 TB of JSON is ~80 worker-hours (RateCommons reports "roughly a day" wall time on 12 runners). UHC's ~2 PB is infeasible to brute-force, so fingerprint, cluster and diff.
- **Schema detection:** the `version` field (CSV row 2 / JSON top level) plus header heuristics (tall vs wide via `payer_name` column vs `standard_charge | X | Y` pattern). Pre-template, free-form files (Excel, PDFs, HTML) are the long tail: Moqri found 14 XLSX, 27 HTML, and 346 unknown-format URLs. An LLM-assisted, human-reviewed column-mapping step is a reasonable place to apply LLMs, but there is no published accuracy evidence, so mapped outputs should carry a "mapping_method" flag and a review status.
- Run the CMS validator asynchronously per file version and store its error and alert JSON as a data-quality signal exposed through the API (e.g., `/hospitals/{ccn}/files/{id}/validation`).

### Gaps
- I found no published accuracy numbers for LLM schema mapping of hospital MRFs.
- I found no benchmarks for ijson or Go encoding/json on TiC files specifically. The figures above are for custom Rust and Go parsers versus a Python v0.

---

## 4. Normalization and entity resolution

### Takeaway
The highest-value normalization steps are the following.
- **Hospital → CCN linking** via the file's Type 2 NPI → NPPES address, then EIN, then header address. Name matching is unreliable.
- **Payer and plan canonicalization.** One project reduced 21,668 raw payer strings to 200 featured brands. DoltHub left payer names raw.
- **Converting percent-of-charges to dollars** using the hospital's own gross charge.
- **Medicare benchmarking** from CMS fee schedules (PFS RVU × GPCI × CF; OPPS Addendum B × wage index; the IPPS pricer).
- **Plausibility filters**, for example:
  - excluding rates outside 0.15x–15x of the state's Medicare PFS amount, or below 10% or above 1,000% of Medicare;
  - flagging placeholders such as $0.01 or "nine 9s";
  - claims- or specialty-based removal of "zombie" or "ghost" rates.

### Cited Findings

**Hospital linking**
- RateCommons attaches files to hospitals by `type_2_npi` → NPPES address → site CCN (2,273 files), then by EIN, then by street addresses in the file header (+192 files). Files whose NPIs span more than three hospitals are not attached. "Name matching of locations to CCNs is unreliable across states ('Texas Health' matched 'Texas County')". — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Moqri Lab derives a CCN → EIN crosswalk from price-file names (`<EIN>_<name>_standardcharges`) and counts campuses per CCN. One CCN can span several campuses (AdventHealth Orlando: 3,289 beds). — [Moqri-Lab/hospitals](https://github.com/Moqri-Lab/hospitals)

**Payer and plan normalization**
- Hospital Ledger: 72,951 CCN × raw-payer-string rows, and 21,668 raw payer strings mapped to "200 featured" canonical payer brands (`/api/payers-index`). — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)
- RateCommons maps hospital payer text to carrier + program (commercial, Medicare Advantage, Medicaid, Medicare, Tricare, VA, workers' comp, self-pay) by regex. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- DoltHub left `payer_name` values "in the forms that the hospitals provided them". — [DoltHub: How to use our hospital price database](https://dolthub.com/blog/2023-06-28-how-not-to-hpt) (via search summary)
- TiC network identity: RateCommons does not use names for identity. A provider group is a TIN plus a sorted NPI list (`npi: [0]` means the whole TIN). Network sets are hashed IDs, and payers with thousands of networks are grouped by product. — [RateCommons README](https://github.com/Harshu-Pande/ratecommons)
- The 2026 TiC final rule requires one in-network file **per provider network**, with a public-facing network name plus a required network identifier and product type. Rate and allowed-amount files move to **quarterly** updates starting in 2027. New Taxonomy, Utilization and Text files are added; the taxonomy file is meant to exclude unlikely provider-rate combinations. The proposed change-log file was **not** finalized. The rule was published 2026-10-06. Compliance dates differ across secondary sources: the first rebuilt rate files are cited for March 6 or April 1, 2027; taxonomy around September 2027; utilization July 1, 2028. — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [Turquoise summary](https://turquoise.health/resources/blog/transparency-in-coverage-final-rule-2026-what-changes-for-payer-machine-readable-files); [Lexology](https://www.lexology.com/library/detail.aspx?g=cdd6d993-b260-4035-9d7a-b5e3f77567ea); [Neolytix](https://neolytix.com/articles/transparency-in-coverage-rule/)

**Effective dollar amounts, cross-source triangulation and benchmarks**
- RateCommons converts percent-of-charges rows to a dollar estimate using the item's gross charge. Example: Barnes-Jewish 70553, Aetna 61.4% × $4,629 = $2,842, against the hospital file's $2,361 median (0.83). — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Hospital vs insurer file triangulation for imaging codes:
  - UHC had any institutional rate for only 3% of hospital × code pairs; of the dollar pairs, 37% agreed within 3%.
  - Aetna covered 26% of pairs, mostly percent-of-charges; 11% agreed within 3%.
  - Cigna covered 19% of pairs; 27% agreed within 3%.
  
  RateCommons' rule: hospital-file fees fill gaps, and insurer percent-of-charges rows are converted to dollars with the hospital's own gross charge. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Medicare PFS computation: PPRRVU columns are fixed by CMS, and header detection by text failed because "HCPCS" itself looks like a code. State amounts use the mean locality GPCI. 99213 national = $95.19 at CF 33.4009. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Milliman defines percent of Medicare as commercial allowed divided by Medicare allowed, with claims repriced to a fixed fee-schedule year. It notes that DSH, uncompensated care and IME add about 21% to IPPS payments, which affects the denominator. Vendors compute Medicare from RVU × GPCI × CF (professional), Addendum B × wage index (outpatient), and the IPPS pricer (inpatient). — [Milliman 2025](https://www.milliman.com/en/insight/commercial-reimbursement-benchmarking-medicare-ffs-rates-2025); [Gigasheet how-to](https://www.gigasheet.com/how-to/reimbursement-benchmark-new-payer-contract) (via search summary)
- Turquoise's Clear Rates pipeline has three stages: ingestion, transformation and imputation. It imputes DRG rates by normalizing with CMS weights. Every rate keeps its methodology and source file, and is scored for confidence based on how many sources validate it. — [Turquoise Clear Rates](https://turquoise.health/products/clear_rates_data); [Turquoise Q4 2025 Impact Report](https://static.turquoise.health/impact-reports/Turquoise_Health_Q4_2025_Impact_Report_xofw9nL.pdf) (via search summary)

**Outliers and placeholders**
- Turquoise's payer transparency score treats rates below 10% or above 1,000% of Medicare as implausible for certain negotiated types, with different thresholds for rates under $500. — [Turquoise payer transparency score methodology](https://blog.turquoise.health/payer-transparency-score-methodology/) (via search summary)
- RateCommons flags from Cigna:
  - 2,960,698 price lists with several amounts under identical terms;
  - 260,368 provider groups with a stray `0` NPI;
  - 183,295 duplicate groups;
  - 17,328 unresolved provider references;
  - 5,028 TINs needing trimming;
  - 1,731 placeholder amounts ($0.01 or less).
  
  The patient app hides rates outside 0.15x–15x of the state's Medicare PFS. It drops "ghost" rates unless a clinician of the right specialty practices at the site, with Medicare billing as evidence. An audit found that 73–90% of imaging "places" in six metros had no evidence of a scanner. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Serif: several payers posted files with negotiated rates of 0.00. Some payers drop leading zeros from EINs. Serif filters zombie rates with claims validation. — [Serif: Learnings from MRF Land](https://www.serifhealth.com/blog/learnings-from-mrf-land); [Serif methodology](https://www.serifhealth.com/platform/data/coverage-and-methodology) (via search summary)
- The CMS validator alerts on "Nine 9s used for estimated amount". — [CMSgov/hpt-validator-cli](https://github.com/CMSgov/hpt-validator-cli)

**Code licensing (affects normalization and the API)**
- CPT descriptor text is AMA-copyrighted. RateCommons withholds text for CPT-shaped codes, CDT, revenue codes and proprietary DRG groupers (APR-DRG), and keeps text for HCPCS Level II, MS-DRG, ICD, APC, HIPPS and NDC. Cigna files put CPT short descriptors in `name` for 94,234 of 116,566 codes; RateCommons published these by mistake and then split them into a private bucket. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md); [RateCommons README](https://github.com/Harshu-Pande/ratecommons)
- nathansutton normalizes CPT and HCPCS via the OHDSI Athena vocabulary and excludes hospital-specific items (room types, facility fees) that do not map to standard codes. — [nathansutton](https://github.com/nathansutton/hospital-price-transparency)

### Inferences
- **Canonical model** **[recommendation]**:
  - `hospital` (CCN; NPIs; EIN; campus; system);
  - `payer` (canonical carrier) → `program` (commercial, MA, Medicaid, ...) → `plan/product`, with `raw_payer_string` kept;
  - `code` (system, code, modifier; descriptor only where licensable);
  - `charge` (type: gross, cash, negotiated $, negotiated %, algorithm, min/max, allowed percentiles and count; methodology; drug units);
  - `effective_amount` (derived $, method, confidence);
  - `medicare_benchmark` (fee schedule, year, locality, amount, ratio);
  - `quality_flags`;
  - `provenance` (file sha256, row pointer, fetched_at, valid_from/valid_to).
- **Payer normalization** should be a curated alias table, regex plus human review, possibly LLM-suggested. The scale is manageable: tens of thousands of raw strings, a few hundred canonical brands. It is a moat-building asset worth versioning.
- **Drug unit normalization** (NDC × `drug_unit_of_measurement` and type): no published approach was found, so plan for a dedicated workstream.

### Gaps
- Search budget ran out before I could find published payer-name normalization methods or accuracy figures from Turquoise, Serif or academia, and before I could find NDC/drug-unit normalization practices.
- I found no published method for evaluating `negotiated_algorithm` text into dollars beyond imputation (Turquoise) and "% of charges × gross charge" (RateCommons).

---

## 5. Storage and query engines (with rough costs)

### Takeaway
Most open projects converge on immutable raw files in object storage (R2/S3), normalized Parquet with zstd, and DuckDB, with serving layers of precomputed per-code, per-state partitions. Postgres is used for registries, manifests and moderate-size serving: EndurantDevs runs Postgres with a staging-to-live table swap. For hospital-only data (about 1–3B rows, tens of GB), any of Postgres with partitioning, ClickHouse, or DuckDB over sorted Parquet works. ClickHouse or DuckDB are cheapest for national analytics. TiC needs a lakehouse-style batch layer (Parquet, optionally Iceberg) plus a serving store organized by code, state and payer. Raw TiC archives are too large to keep: tens to hundreds of TB per month.

### Cited Findings

**Patterns in production open projects**
- **RateCommons:**
  - Parquet datasets on Hugging Face, readable with DuckDB, pandas or Polars straight from `hf://datasets/ratecommons/<payer>`.
  - Serving "packs" sort rates by code in 50k-row groups, split provider-set → list tables by state, and split group → NPI tables by state.
  - Hospital rates are bucketed into 4,096 files by md5(code)[:3] (max 15 MB each), so a serverless front end can fetch only the file it needs.
  - Writer fix: 50k rows or 256 MB per row group with dictionary encoding and zstd 6 rewrote a 1.1 GB part to 0.445 GB. Earlier un-dictionaried writes had bloated Aetna's provider_set to 481.5 GB from 137.6 GB of inputs.
  - — [RateCommons README](https://github.com/Harshu-Pande/ratecommons); [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- **RateCommons serving lessons:**
  - Vercel serverless functions running DuckDB used about 4.5h of "Active CPU" in 30 days, with one day at 2h24m from ~380 requests. All-payer state distributions took 45–49 CPU-s because 2 GB memory forced re-reading.
  - After fixes (pushing price filters below provider expansion, hashing once, precomputing numbering), the cost fell to 11–24 CPU-s.
  - The team then moved to one persistent server (a Hugging Face Docker Space with 2 vCPU and 16 GB) with a 30 GB cache, 9 GB DuckDB memory, 3 concurrent queries, a result cache, and a CDN-cacheable status endpoint.
  - — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- RateCommons builds big payers' packs in DuckDB on CI runners with 104–145 GB of disk. They repeatedly hit out-of-memory and disk-full errors: 88 GB disk filled, ~90 GB of spill, a 6.5 GB memory cap. They fixed these with hash slicing. Some packs: BCBS 312M rate rows, 1.03B pg_npi rows, 17.8 GB; Aetna 45 GB, 391M rate rows. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- **Hospital Ledger:** a SQLite mirror for registry and probes, JSONL, and per-hospital standardized JSON on R2 served by SSR on Cloudflare Workers (`/api/prices/{ccn}`, `/api/cpt-index`). — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)
- **EndurantDevs healthcare-mrf-api:**
  - Pipeline: CLI → ARQ queues (Redis) → import workers → Postgres staging → publish (replace, `_old` swap, or snapshot pointer) → live tables → Sanic API.
  - It has a Rust scanner (`ptg2_scanner`) for TiC.
  - It also combines NPPES, marketplace PUFs, Census and HUD ZIP crosswalks for geography.
  - — [EndurantDevs architecture.md](https://github.com/EndurantDevs/healthcare-mrf-api/blob/main/docs/architecture.md); [EndurantDevs README](https://github.com/EndurantDevs/healthcare-mrf-api)
- **Payerset:** Hive-partitioned Parquet (partition keys such as `npi_left` and `bc_left` inferred at query time), at most one row per (npi, billing_code) per file. Delivered to customer cloud storage, warehouses, or Snowflake Marketplace, refreshed quarterly. — [Payerset algorithm docs](https://docs.payerset.com/data-lake/payerset-price-transparency-algorithm); [Payerset pricing](https://payerset.com/pricing/) (via search summary)
- **DoltHub:** a Dolt version-controlled SQL database with branch and PR contributions. Its V3 database got stuck in an old storage format whose indexes prevent migration. — [DoltHub State of HPT data](https://www.dolthub.com/blog/2025-01-28-state-of-hospital-price-transparency-data/) (via search summary)
- **Databricks:** Spark streaming into Delta tables (bronze JSON chunks → silver tables). — [hls-payer-mrf-sparkstreaming](https://github.com/databricks-industry-solutions/hls-payer-mrf-sparkstreaming)
- Several 2026 portfolio-style GitHub repos use DuckDB + dbt (local-first), PySpark + Delta + Airflow medallion lakehouses, or Snowflake proofs of concept. Examples: jakegussler/hospital-price-transparency-analytics, SanthoshKumar020/hospital-price-transparency-lakehouse, sfc-gh-swgoel/Providence-Contract-IQ. These are small, illustrative and not production evidence. — [GitHub search results](https://github.com/search?q=price-transparency+mrf&type=repositories)

**Compression and bytes per row (published)**
- Raw TiC JSON → gzip runs about 19–22:1. Aetna wave 1 went 3.29 TB of JSON → 261 GB gzip → 140 GB map output (0.54x gzip) → 17.6 GB of deduplicated facts. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- **[computed from cited figures]** Bytes per row:
  - hospital rates: 12.8 GB / 895M ≈ 14 bytes/row;
  - Cigna pack: 8.1 GB / 401M ≈ 20 bytes/row;
  - UHC facts: 78 GB / 2.59B ≈ 30 bytes/fact.
  
  — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- AccessMRF: 3.4 GB of JSON → 14.0M price rows → ~32 MB zstd Parquet (~2.3 bytes/row, with repetitive parent fields) **[computed]**. — [AccessMRF/tic-mrf-parser](https://github.com/AccessMRF/tic-mrf-parser)
- Hospital Ledger: 107 GB raw → 5.8 GB gzipped parsed output (~18x). — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)

**Cloud list prices (December 2026; verify before budgeting)**
- **Cloudflare R2:** $0.015/GB-month Standard and $0.01 Infrequent Access; Class A operations $4.50/M, Class B $0.36/M; **zero egress**. Free tier: 10 GB-month, 1M Class A, 10M Class B. — [Cloudflare R2 pricing](https://developers.cloudflare.com/r2/pricing); [Cloudflare R2](https://www.cloudflare.com/r2/)
- **ClickHouse Cloud:** storage ~$25.30/TB-month; compute $0.2181 per unit-hour on Basic and ~$0.2985 on Scale (1 unit = 2 vCPU / 8 GiB). Basic example: from $66.52/month for 1 replica + 500 GB. — [ClickHouse pricing](https://clickhouse.com/pricing); [ClickHouse billing overview](https://clickhouse.com/docs/cloud/manage/billing/overview) (via search summary)
- **MotherDuck:** Lite plan with 10 compute-unit hours/month and 10 GB storage; storage $0.04/GB-month (us-east-1); Pulse $0.60/h and Standard $2.40/h compute. The Business plan was reportedly raised from $100 to $250/month; that comes from a third-party source, unverified. — [MotherDuck pricing docs](https://motherduck.com/docs/about-motherduck/billing/pricing/); [MotherDuck pricing](https://motherduck.com/product/pricing/) (via search summary)
- **BigQuery** on-demand: $6.25/TiB scanned, first 1 TiB/month free. — [BigQuery pricing](https://cloud.google.com/bigquery/pricing) (via search summary)

### Inferences (engine fit)

| Engine | Low-latency lookups (code + geo + payer) | Bulk analytics / export | Fit for hospital-only | Fit for + TiC | Notes |
|---|---|---|---|---|---|
| Postgres (+ partitioning by state or code; Citus for scale-out) | Excellent with composite B-tree indexes; mature for APIs, auth, PostGIS radius search | Weak beyond ~1B rows; 5–10x the bytes of Parquet | Good (1–3B rows is feasible with partitioning) | Poor as the main store; fine for registries and manifests | EndurantDevs pattern: staging → swap |
| ClickHouse (self-hosted or Cloud) | Very good if ORDER BY (code, state, payer); sub-second aggregates | Excellent; compresses like Parquet | Excellent | Good (billions of facts) | Cloud adds cost for always-on compute |
| DuckDB over Parquet (R2/S3) | Good when files are pre-partitioned and sorted by code; RateCommons needed a persistent server and caches | Excellent; zero-copy export of the same files | Excellent and cheapest | Good for batch; serving needs precomputed packs | Serverless CPU limits bite |
| MotherDuck | Managed DuckDB; good for internal analytics | Good | Good | Moderate | Pricing in flux |
| Iceberg / Delta on object storage | Not a serving layer | Excellent for versioned lake, time travel, schema evolution | Overkill at MVP | Useful once TiC history is kept | Spark, Trino or DuckDB readers |
| BigQuery / Snowflake / Databricks | Not for per-request API latency or cost | Excellent; Snowflake Marketplace is a distribution channel (Payerset) | Overkill | Good for batch at scale (Databricks reference exists) | Per-TiB scan pricing punishes API traffic |

- **[estimate] Monthly cost, hospital-only national.** Assumptions:
  - ~1.1 TB raw snapshot, ~14% monthly churn, every version kept;
  - ~30 GB normalized Parquet;
  - a serving DB of ~100–200 GB if Postgres;
  - one always-on API server.
  
  Line items:
  - Object storage on R2: ~$20–60/month in year 1, growing ~$2–3/month each month as versions accumulate.
  - Serving: one ClickHouse Cloud unit 24×7 is ≈ $159/month (0.2181 × 730 h) plus negligible storage, or a managed Postgres at ~$100–400/month, or a self-managed DuckDB VM at ~$50–200/month.
  - Crawl and parse compute: under $100/month.
  - **Total: roughly $200–700/month.**
- **[estimate] Monthly cost with TiC (big national payers + Blues).** Do not archive raw TiC; at ~100 TB/month the R2 bill alone would be ~$1,500/month for each month retained. Keep manifests, fingerprints, and normalized facts.
  - Normalized facts plus serving packs: ~1–10 TB, which is $15–150/month on R2 or $25–250/month on ClickHouse storage.
  - Compute for a quarterly (2027+) reprocessing cycle: hundreds to a few thousand vCPU-hours, very roughly $200–3,000 per cycle on spot or CI. RateCommons did it on free GitHub Actions and Kaggle runners at the cost of significant operational fragility.
  - Serving ClickHouse at 4–8 units 24×7: ≈ $640–1,750/month at Basic or Scale list prices.
  - **Total: roughly $1,000–5,000/month plus engineering time.** Vendor "data lake" licensing (Serif, Payerset) is the build-vs-buy alternative.

### Gaps
- I found no published Postgres-at-scale benchmark specific to price transparency data, and no ClickHouse or DuckDB blog posts specific to MRFs; the search did not surface any.
- AWS S3 and GCS list prices and Snowflake or Databricks costs were not retrieved this session.

---

## 6. API design

### Takeaway
The commercial leaders expose a small set of REST resources (providers, payers, networks, codes, rates, distributions, service packages), document them with OpenAPI 3.1, authenticate with OAuth 2.0 client credentials or API keys, and now all ship MCP servers: Turquoise, Serif, Payerset and RateCommons. Public-sector exemplars (openFDA, NPPES) show the value of free keys, generous published rate limits, and bulk downloads for deep pagination. Plain REST + OpenAPI + an MCP layer + Parquet bulk export fits the developer and AI-agent audience better than GraphQL.

### Cited Findings
- **Turquoise:**
  - Consumer Pricing API: OpenAPI 3.1.0, 15 operations across providers, payers, networks, Standard Service Packages, prices and personalized estimates.
  - One OAuth 2.0 client-credentials token works for REST and MCP; MCP needs the `read:mcp` scope.
  - Personalized estimates need `read:eligibility` plus a signed BAA.
  - A hosted MCP ("Turquoise Connector") offers five workflow-shaped tools, for example `find_entity`. The endpoint URL differs between sources (mcp.turquoise.health vs consumer-mcp.turquoise.health).
  - — [API Evangelist profile: Turquoise](https://github.com/api-evangelist/turquoise-health); [Turquoise Connector (MCP) guide](https://turquoise.health/resources/blog/guide-to-the-turquoise-connector-mcp) (via search summary)
- **Serif:** Rates API and Distributions API (by CPT/DRG, payer, provider, geography), a public Payer Inventory (200+ payers with network-quality scoring, monthly), Datasets & Extracts, and an MCP server. — [API Evangelist profile: Serif](https://github.com/api-evangelist/serif-health)
- **Payerset:** Billing Codes, Hospital MRF (discovery), Payers, Providers (NPI/TIN) and Rates APIs, an MCP server, and Postman collections. — [API Evangelist profile: Payerset](https://github.com/api-evangelist/payerset)
- **RateCommons** (open):
  - REST: `POST /api/tool/<name>` with schemas at `/api/tools`.
  - MCP at `/mcp`, no key. Tools: `lookup_rates`, `market_distribution`, `provider_rates`, `rank_providers`, `compare_providers`, `benchmark_provider`, `network_breadth`, `provider_networks`, `find_plans`, `list_products`, `search_providers`, `code_info`, `medicare_rate`, `data_status`, `run_sql`.
  - Answers carry coverage notes.
  - Bulk access is Parquet on Hugging Face.
  - Ops lesson: an apex → www 301 turned MCP POSTs into GETs and broke clients.
  - — [RateCommons README](https://github.com/Harshu-Pande/ratecommons); [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- **Hospital Ledger:** JSON API (`/api/prices/{ccn}`, `/api/cpt-index`, `/api/payers-index`), CC0 data, and an LLM FAQ rate-limited to 20 questions/min/IP with an 8 KB body cap. — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)
- Open MCP for raw TiC streaming: alexandriashai/mcp-negotiated-rates ("MCP server for streaming Transparency in Coverage MRF files — find insurer negotiated rates by billing code"). — [GitHub search result](https://github.com/alexandriashai/mcp-negotiated-rates)
- **openFDA:** a free API key. With a key, 240 requests/min and 120,000/day per key; without one, 240/min and 1,000/day per IP. The key can be passed as a basic-auth username; HTTPS only. — [openFDA authentication](https://open.fda.gov/apis/authentication)
- **NPPES NPI Registry API v2.1:** max 200 results per request, `skip` up to 1,000 (1,200 records total), with the bulk dissemination file beyond that. Versions 1.0 and 2.0 are retired. — [npi R package docs](https://search.r-project.org/CRAN/refmans/npi/html/npi_search.html); [NPPES API help](https://npiregistry.cms.hhs.gov/registry/help-api) (via search summary)
- CPT descriptor licensing: RateCommons' rule is to "publish code numbers, never republish CPT descriptions", withholding licensed text in API responses. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

### Inferences
- **Resource sketch** **[recommendation]**:
  - `GET /v1/codes?q=knee+mri` (search);
  - `GET /v1/codes/{system}/{code}`;
  - `GET /v1/hospitals?near=ZIP&radius_mi=25`;
  - `GET /v1/hospitals/{ccn}`;
  - `GET /v1/prices?code=73721&near=84101&radius_mi=50&payer=regence&plan=...&charge_type=negotiated` (cursor-paginated; each row carries `effective_amount`, `medicare_ratio`, `quality_flags`, `source_file`);
  - `GET /v1/prices/stats` (percentiles per code × geography × payer);
  - `GET /v1/hospitals/{ccn}/history?code=...` (valid_from/valid_to);
  - `GET /v1/payers` with aliases;
  - `GET /v1/files/{id}` for provenance and validation;
  - `POST /v1/exports` → signed R2 URL to a Parquet or CSV extract.
- Use cursor pagination with no deep `skip`, which avoids NPPES's 1,000-skip ceiling. Expose bulk Parquet for anything larger, matching the openFDA and NPPES split between API and bulk.
- Versioning: a `/v1` path plus a `data_release` parameter (monthly or quarterly snapshot IDs) so results are reproducible. Generate SDKs from OpenAPI 3.1. Expose an MCP server whose tools mirror the REST endpoints, and include coverage and quality notes in answers, as RateCommons does.
- Rate limits: free keys at openFDA-like tiers (for example, 1k/day without a key and 100k+/day with one), 429 + Retry-After, per-key quotas for paid tiers.

### Gaps
- Turquoise, Serif and Payerset rate limits and prices: the API Evangelist profiles link to them, but the pages were not reachable this session.
- CMS data.cms.gov API design details were not researched.

---

## 7. Search over procedures (plain language → codes; shoppable bundles)

### Takeaway
Plain-language search needs a licensed or self-built synonym layer, because CPT descriptor text cannot be freely republished. It also needs bundles that group primary and ancillary services. Turquoise publishes an "open library" of Standard Service Packages for this. Regulation defines 300 hospital shoppable services, 70 of them CMS-specified, and TiC has a 500-item list. RateCommons narrows to "62 common services" for all networks. I found no published evaluation of embedding- or LLM-based query-to-code mapping in this domain.

### Cited Findings
- Turquoise's "Standard Service Packages (SSP)" are described as "Turquoise's open library of Standard Service Packages, which gather all medical services, materials and fees associated with a healthcare procedure". They are exposed in its API. — [API Evangelist profile: Turquoise](https://github.com/api-evangelist/turquoise-health)
- Hospitals must display 300 shoppable services, 70 of them CMS-specified, in a consumer-friendly format, or provide an estimator tool (45 CFR 180.60; regulatory text, not re-fetched this session). CMS offers a voluntary shoppable-services sample file with a "CMS-Specified Shoppable Service Offered by Hospital" column. — [eCFR 45 CFR 180.60](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-E/part-180/subpart-B/section-180.60); [CMS HPT repo, Consumer-friendly display](https://github.com/CMSgov/hospital-price-transparency)
- mrfparse filters TiC files to "the CMS' 500 shoppable services" via a CSV of CPT/HCPCS codes. — [danielchalef/mrfparse](https://github.com/danielchalef/mrfparse)
- RateCommons serves "the 62 common services for every network" and every code for main networks. It also runs a patient price checker ("common scans, visits and tests, with prices by ZIP code and plan"). — [RateCommons README](https://github.com/Harshu-Pande/ratecommons)
- Hospital Ledger's cross-hospital index covers 5,000 distinct CPT/HCPCS codes (19.7M coded rows). — [hospital-ledger README](https://github.com/barkleesanders/hospital-ledger)
- CPT descriptors are AMA-copyrighted (see §4). HCPCS Level II, MS-DRG, APC, ICD and NDC text can be republished. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

### Inferences
- **Approach** **[recommendation]**:
  1. Write and own lay-language names and synonyms for a curated set of a few hundred services (the CMS 70 + TiC 500 + top volume). These descriptions must be original rather than copied from CPT, or come from an AMA license.
  2. Embed those lay names and synonyms, using vector search (pgvector or ClickHouse vector) or a hybrid of BM25 and vectors.
  3. Map each service to a bundle definition (primary code plus ancillaries such as facility fee, anesthesia, imaging read), inspired by SSPs.
  4. Use an LLM only to rewrite or disambiguate queries into bundle IDs, with deterministic retrieval underneath. This also suits MCP tool use.

### Gaps
- Search budget ran out before I could retrieve Turquoise SSP licensing and format details, the CMS 70-service list itself, or any published evaluation of embeddings or LLMs for CPT lay search.

---

## 8. Reference architectures and open-source projects (languages and lessons)

### Takeaway
The most informative public reference in December 2026 is **RateCommons**: TiC + hospitals, a Python + Rust core, DuckDB, Parquet on Hugging Face, an MCP server, and a detailed decisions log. It is complemented by the **Moqri Lab** hospital catalog (discovery), **Hospital Ledger** (an end-to-end hospital crawler with an API on Cloudflare), **hpt-parser-rs** and **AccessMRF** (fast parsers), and the **CMS validators**. Commercial players publish little architecture detail. Serif and Turquoise blogs give lessons but not stacks.

### Cited Findings (catalog)

| Project | Scope | Language / stack | Notable lessons | Source |
|---|---|---|---|---|
| RateCommons | TiC (Cigna, Aetna, BCBS, Anthem, UHC in progress) + national hospital MRFs; web app, API, MCP | Python pipeline + Rust core (`ticcore`); DuckDB; pyarrow; Parquet on Hugging Face; GitHub Actions + Kaggle runners; Vercel / HF Space / Cloudflare | Content-hash IDs; change-only history; fingerprint before download; parser, not decompression, is the bottleneck; DuckDB memory and disk limits; serverless CPU limits; licensing of CPT text | [README](https://github.com/Harshu-Pande/ratecommons), [DECISIONS](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md) |
| Moqri Lab Hospital Price Transparency Hub | Catalog of every hospital's `cms-hpt.txt` and MRF metadata | Python (`hpthub`), weekly GitHub Action | Website discovery from Wikidata, OSM and health-system rules; archive fallback; never bypass bot protection | [repo](https://github.com/Moqri-Lab/hospitals) |
| Hospital Ledger | End-to-end hospital MRF crawler, compliance watchdog, API | Python pipeline, SQLite, Cloudflare Workers + R2, Workers AI | US-pinned edge fetch; 21,668 → 200 payer brands; daily waves | [repo](https://github.com/barkleesanders/hospital-ledger) |
| nathansutton/hospital-price-transparency | Git-scraping of cash and gross prices, 5,000+ hospitals | Python (uv, Pydantic), GitHub Actions, Claude self-healing | Git as SCD-2 history; LLM repair loop via PRs | [repo](https://github.com/nathansutton/hospital-price-transparency) |
| hpt-parser-rs / hpt-validator-rs | Hospital MRF streaming parser and validator port | Rust | 2.5 GB CSV → Parquet in 4.5 s, 62 MB RSS; lenient parsing | [repo](https://github.com/digitalashes/hpt-parser-rs) |
| CMS hpt-validator / CLI / hpt-tool | Official HPT validation (v2.1, v2.2, v3.0) | TypeScript / Node | OOM with many errors; use error limits | [validator](https://github.com/CMSgov/hpt-validator), [CLI](https://github.com/CMSgov/hpt-validator-cli) |
| CMS price-transparency-guide (+ validator) | TiC schemas; schema validator | JSON schema; C++/TS validator | ToC files reduce duplication | [guide](https://github.com/CMSgov/price-transparency-guide), [validator](https://github.com/CMSgov/price-transparency-guide-validator) |
| AccessMRF tic-mrf-parser | TiC URL → Parquet in one pass | Go | 3.4 GB JSON in ~15 s, 285 MB RSS | [repo](https://github.com/AccessMRF/tic-mrf-parser) |
| mrfparse | TiC → Parquet (shoppable subset) | Go + simdjson-go (AVX2) | 80 GB in <5 min on 12 cores; unmaintained | [repo](https://github.com/danielchalef/mrfparse) |
| Databricks hls-payer-mrf-sparkstreaming | TiC → Delta | Scala Spark custom source | Single JSON object can't be split; OOM without a custom reader | [repo](https://github.com/databricks-industry-solutions/hls-payer-mrf-sparkstreaming) |
| EndurantDevs healthcare-mrf-api | Multi-source public healthcare data API including TiC | Python (Sanic, ARQ/Redis), Postgres staging → live swap, Rust scanner | Named pipeline phases; publish via table swap | [repo](https://github.com/EndurantDevs/healthcare-mrf-api) |
| DoltHub transparency-in-pricing | Community-bounty hospital DB (4 versions) + 1 TiC | Dolt (versioned SQL) | Bounties scale collection, not quality; format lock-in; payer names left raw | [DoltHub 2025](https://www.dolthub.com/blog/2025-01-28-state-of-hospital-price-transparency-data/) |
| TPAFS / Persius transparency-data | Hospital and insurer MRF link lists | Data repo (CC BY-SA 4.0) | Seed source used by Hospital Ledger (7,191 URLs) and Moqri; share-alike license | [repo](https://github.com/TPAFS/transparency-data) |

- **Serif lessons:**
  - Two-stage ToC → network indexing.
  - Shims for malformed JSON and HTTP-200-for-missing.
  - Remote provider-reference URLs fail.
  - Zero-rate placeholder files.
  - Build test files by sampling a big file.
  - Spark/Glue/EMR is hard to debug; a laptop-capable extractor.
  
  — [Serif: Learnings from MRF Land](https://www.serifhealth.com/blog/learnings-from-mrf-land); [Serif: Indexing MRFs](https://www.serifhealth.com/blog/keeping-our-network-library-up-to-date-indexing-mrfs) (via search summary)
- **Academic pipelines:**
  - AJMC 2025 (Muhlestein & Pathak) built cleaned files by "ingesting the machine-readable files and then parsing and deduplicating" each insurer's major national plan. It found physician data more complete than inpatient, and inpatient benchmarking inadequate.
  - A PMC study used Trilliant Health–normalized TiC data (UHC, BCBSIL, three 2023 snapshots).
  - Georgetown CHIR notes many researchers buy cleaned TiC data from vendors.
  
  — [AJMC](https://www.ajmc.com/view/price-transparency-with-gaps-assessing-the-completeness-of-payer-transparency-in-coverage-data); [PMC11415782](https://pmc.ncbi.nlm.nih.gov/articles/PMC11415782/); [Georgetown CHIR](https://chir.georgetown.edu/considerations-for-federal-agencies-tasked-with-improving-health-plan-price-transparency-data/)

### Inferences
- **Common language choices:** Python for orchestration and normalization; Rust or Go for the TiC hot path (RateCommons, EndurantDevs, AccessMRF, mrfparse); TypeScript only where the CMS validator is reused. DuckDB is the common analytical engine across open projects.
- **Lessons that recur across projects:**
  1. Keep raw values and flags, and never drop data silently.
  2. Use content-hash identity to deduplicate near-copies.
  3. Precompute serving partitions; don't run ad-hoc scans per request.
  4. Plan memory and disk explicitly (spill, slicing).
  5. Treat code-text licensing as a first-class concern.
  6. Attach entities by identifiers (NPI, TIN, CCN), not names.

### Gaps
- RAND's and Harvard's specific pipeline code was not found. The Harvard Computational Biomed TiC page surfaced in search but was not reachable.
- The Gigasheet and HN discussions beyond the Turquoise post were not retrieved.

---

## 9. Recommended phased approach for a small team

### Takeaway
Start with national hospital MRFs, not a few states. Discovery is already mapped by open catalogs, the full raw snapshot is about 1 TB, and normalized data is tens of GB, so national coverage costs little more than a few states and is a stronger product claim. Add TiC selectively: Cigna and BCBS BlueCard first, as RateCommons did, because they are the smallest. Wait for the 2027 per-network quarterly files before tackling UHC-scale payers, or license normalized TiC.

### Cited Findings (inputs to the phasing)
- Open catalogs already list `cms-hpt.txt` and MRF URLs for about 5,000 CCNs (Moqri Lab; MIT code, CMS data public domain), plus 7,191 TPAFS links (CC BY-SA). — [Moqri-Lab/hospitals](https://github.com/Moqri-Lab/hospitals); [hospital-ledger](https://github.com/barkleesanders/hospital-ledger)
- A national hospital build (3,219 files → 895M rows → 12.8 GB) ran in about 50 minutes of wall time on CI runners. — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- Relative TiC sizes: Cigna ~0.5 TB of JSON (2B rates; 17.6 runner-hours); BCBS BlueCard 0.12 TB for national Blue coverage; Aetna ~72 TB of JSON; UHC 93.8 TB gzip (~2 PB of JSON). — [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)
- From 2027, TiC moves to quarterly, per-network files with network IDs. — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [Turquoise summary](https://turquoise.health/resources/blog/transparency-in-coverage-final-rule-2026-what-changes-for-payer-machine-readable-files)
- Hospital files now carry claims-based allowed-amount percentiles and counts (v3.0, enforced from April 2026). They supply most facility fees: insurer files gave a usable facility fee for only a minority of hospital × code pairs. — [CMS v3.0 dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV); [RateCommons DECISIONS.md](https://github.com/Harshu-Pande/ratecommons/blob/main/docs/DECISIONS.md)

### Inferences (proposed phases; all estimates)

- **Phase 0, weeks 0–4: registry and archive.**
  - Load the CMS POS hospital universe.
  - Seed URLs from Moqri and TPAFS (mind CC BY-SA share-alike if redistributing).
  - Build an async HTTP crawler with `cms-hpt.txt` discovery, HEAD and ranged-GET change detection, and sha256-keyed raw storage on R2.
  - Keep the manifest in Postgres.
  - Weekly full sweep and daily HEAD probes; a polite, identifiable UA; no challenge bypass.
- **Phase 1, months 1–3: national hospital MVP.**
  - Streaming parser (Rust or Go, or Python + polars) into canonical tall Parquet, with v2.x/v3.0 handling and lenient flags.
  - CMS validator results stored as quality signals.
  - CCN linking via NPI → NPPES.
  - Payer alias table, with LLM suggestions and human review.
  - Effective-dollar derivation for percent-of-charges.
  - Medicare benchmarks (PFS, OPPS, IPPS, CLFS).
  - Serving from ClickHouse (or Postgres if you prefer one database), with REST + OpenAPI + MCP and Parquet bulk export.
  - Budget: ~$200–700/month infrastructure.
- **Phase 2, months 3–6: history and search.**
  - valid_from/valid_to history API.
  - Lay-language service catalog and bundles (CMS 70 → ~500 services).
  - Data-quality and coverage dashboards.
  - SDKs.
- **Phase 3, months 6–12+: TiC.**
  - Start with Cigna and BCBS BlueCard, then Anthem/Elevance.
  - Use a Rust or Go parser, content-hash deduplication, and per-network fact storage.
  - Defer UHC- and Aetna-scale processing until the April 2027 per-network quarterly format lands, or license normalized TiC from a vendor (Serif, Payerset) and focus on the API and developer experience layer.
  - Budget: ~$1–5k/month plus a dedicated data engineer.

### Gaps
- There are no published cost breakdowns from commercial vendors to validate the estimates above.
- The exact 2027 TiC compliance dates and the new schema version on GitHub were not verified; secondary sources conflict.
