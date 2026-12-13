# Hospital publishing field survey: how US hospitals actually post MRFs and consumer price tools (as of Dec 2026)

**Method note (read first).** This environment could not load hospital websites: WebFetch failed DNS resolution for `intermountainhealth.org` and `www.intermountainhealth.org` (outside the session's allowed network), and the shared WebSearch budget ran out after one query. So the survey does **not** rest on page-by-page browsing. It rests on four open crawl datasets on GitHub, cloned on 2026-12-13. Each one fetched hospital `cms-hpt.txt` files and MRF headers or bytes directly:
- **Moqri-Lab/hospitals** ("Moqri"): a weekly crawl of every CMS-certified hospital's `cms-hpt.txt`, plus an HTTP HEAD of every `mrf-url`. Domains were checked 2026-12-07 and the last commit is 2026-12-11. The crawler identifies itself with the User-Agent `hpt-hub/0.1 (open hospital price transparency research registry; +https://github.com/Moqri-Lab/hospitals)`. Sources: [README](https://github.com/Moqri-Lab/hospitals/blob/main/README.md), [http.py](https://github.com/Moqri-Lab/hospitals/blob/main/hpthub/http.py).
- **anthonyisnotadev/cms-hpt-tracker** ("Tracker"): a hospital-by-hospital verification of the 5,419-hospital CMS roster, with each file's declared CMS template version, byte count and in-file date. Most checks ran in Sept 2026. Source: [README](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/README.md).
- **betsyflickinger-max/files.healthcare_price-files-bot** ("FH bot"): downloads and archives whole files. Its `last_bytes` values come from full downloads made in Oct 2026. Source: [README](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/README.md).
- **ChelseaKR/mrf-honest** and **barkleesanders/hospital-ledger**: small graded cohorts plus operations notes on access failures.

These are third-party crawls, so this survey inherits their errors. I found several cross-dataset mismatches, listed under Q2. Page-level facts that need a browser are marked as gaps: page wording, terms of use, click-throughs, and the vendor behind each consumer estimator.

---

## Q1. Deep case study: Intermountain Health

### Takeaway
Intermountain publishes one `cms-hpt.txt` covering **31 hospitals (33 location entries)**: 22 in Utah, 1 in Idaho, 5 in Colorado and 3 in Montana. It lists no hospital in Nevada, Wyoming or Kansas. Every file is a **ZIP served from a Sitecore `.ashx` media handler** on `intermountainhealthcare.org`. Names follow `<EIN>_<hospital-slug>_standardcharges.ashx`. Utah and Idaho files were refreshed in Aug 2026 (declared 2026-08-05); the former SCL Health hospitals in Colorado and Montana were last refreshed in Mar 2026 (declared 2026-03-22). No bot blocking was observed, but HEAD responses carry no Content-Length, and the `.ashx` extension hides the fact that each file is a ZIP.

### Cited Findings
- **The `cms-hpt.txt` file exists at both apex domains, and both redirect to the same text file.** `https://intermountainhealth.org/cms-hpt.txt` and `https://intermountainhealthcare.org/cms-hpt.txt` both redirect to `https://www.intermountainhealth.org/sc10media/files/intermountain-health/locations/hospital-prices/price-transparency.txt`. That file returned HTTP 200, `text/plain`, 13,286 bytes and 33 entries when checked 2026-12-07T20:15Z — [Moqri domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv)
- **The legacy SCL Health domain no longer serves a pointer.** `https://www.sclhealth.org/cms-hpt.txt` redirects to the Intermountain home page and returns HTML ("returned a web page instead of a text file") — [Moqri domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv)
- **The 33 entries, by state** — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv):
  - **Utah, 24 entries / 22 hospitals:** Alta View, American Fork, Bear River Valley, Cedar City, Delta Community, Fillmore Community, Garfield Memorial, Heber Valley, Intermountain Medical Center, LDS, Layton, Logan Regional, McKay-Dee, Orem Community, Park City, Primary Children's (Salt Lake City, Lehi and Taylorsville campuses listed separately), Riverton, Sanpete Valley, Sevier Valley, Spanish Fork, St. George Regional, Utah Valley.
  - **Idaho, 1:** Cassia Regional.
  - **Colorado, 5:** Good Samaritan, Lutheran, Platte Valley, Saint Joseph, St. Mary's.
  - **Montana, 3:** Holy Rosary, St. James, St. Vincent.
  - Every entry has the same single contact at an `imail.org` address.
- **Primary Children's is one hospital in CMS terms.** Its three campuses share CCN 463301, so the 33 entries correspond to 31 CMS hospitals — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **Source pages and MRFs live on `intermountainhealthcare.org`, not the `.org` domain the user started from.** For example, the source page for Intermountain Medical Center is `https://intermountainhealthcare.org/locations/intermountain-medical-center/about/price-transparency`. Its MRF is `https://intermountainhealthcare.org/-/media/files/intermountain-health/locations/hospital-prices/942854057_intermountain-medical-center_standardcharges.ashx` — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv)
- **There are two URL families.**
  - Utah and Idaho files sit under `/-/media/files/...` and all carry EIN `942854057` (Intermountain Health Care Inc.).
  - The former SCL hospitals in Colorado and Montana sit under `/sc10media/files/...` and carry their own EINs, for example `840417134_saint-joseph-hospital`, `810232124_st-vincent-healthcare` and `841103606_lutheran-medical-center`.
  - Source-page slugs also vary: `/about/price-transparency`, `/about/hospital-prices`, `/about/hospital-pricing`, `/about/standard-charges`.
  - Source: [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv)
- **Every Intermountain MRF is a ZIP behind an `.ashx` URL.** HEAD returns HTTP 200 with `Content-Type: application/x-zip-compressed` and a download filename such as `942854057_intermountain-medical-center_standardcharges.zip`. No Content-Length is sent — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **Last-Modified headers fall into four groups** — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv):
  - Utah and Idaho files: 2026-08-31.
  - Former SCL files: 2026-03-28 to 2026-03-30.
  - Primary Children's Salt Lake City: 2026-10-23.
  - St. George Regional: 2026-10-08.
- **The Tracker read CMS template 3.0.0 inside these files** — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv); [Tracker nationwide-verification.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-verification.csv)
  - Intermountain Medical Center: `last_updated_on` 2026-08-05, which matches the user's own download (v3.0.0 wide CSV, about 207 MB, updated 8/5/2026).
  - Primary Children's: 2026-08-05.
  - Saint Joseph (Denver) and St. Vincent (Billings): 2026-03-22.
- **ZIP sizes are small for small hospitals.** Full downloads in Oct 2026 measured 3,599,472 bytes for Garfield Memorial (a 15-bed critical access hospital) and 6,611,934 bytes for Saint Joseph Hospital (Denver) — [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv)
- **Downloads can be slow.** On 2026-09-09 a Tracker GET of the Cassia Regional `.ashx` failed with "request deadline exceeded" — [Tracker recheck attempts](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/rechecks/2026-09-09/recovery-856/attempts.json)
- **Consumer-facing page.** The Tracker fetched `https://intermountainhealthcare.org/for-patients/billing/hospital-price-estimates` (HTTP 200, 505,225 bytes) on 2026-09-09 while looking for Intermountain pricing. It did not save the page body — [Tracker recheck attempts](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/rechecks/2026-09-09/recovery-856/attempts.json). Hospital Ledger lists `https://intermountainhealthcare.org/for-patients/hospital-price-estimates` as an Intermountain source page — [hospital-ledger scoreboard](https://github.com/barkleesanders/hospital-ledger/blob/main/data/hospital_ledger_scoreboard.csv)
- **An older third-party index shows the scale of the IMC file and an earlier v2 format.** Trilliant Health's "oria-data" index reported (search snippet only, not fetched) that the IMC file was last updated 2025-08-28 with 154,502 standard charges and 3,689,334 standard-charge details. It also described Sanpete Valley's file as a wide CSV, schema 2.x, 12.0 MB, updated 2025-09-09 — [Trilliant oria-data IMC](https://oria-data.trillianthealth.com/hospital/intermountain_health_intermountain_medical_center-20c3b); [Trilliant oria-data Sanpete](https://oria-data.trillianthealth.com/hospital/intermountain_health_sanpete_valley_hospital-afd06)
- **Name collision.** "Intermountain Hospital" in Boise (CCN 134002) is a UHS psychiatric hospital, not part of Intermountain Health. Its own `cms-hpt.txt` (a WordPress upload) points to `https://uhsfilecdn.eskycity.net/bh/621658493_intermountain_standardcharges.csv` — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv); [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)

### Inferences
- **No click-through gates the files.** Moqri's HEAD and the FH bot's full download both got HTTP 200 straight from the `mrf-url`, without cookies or JavaScript.
- **A collector should never trust the extension.** Sniff the magic bytes: `PK` means ZIP. Also expect no Content-Length, so stream and unzip on the fly.
- **The two media paths probably reflect the SCL Health site migration.** `/-/media/` and `/sc10media/` are both Sitecore media libraries. Either one could change when Intermountain consolidates, so re-read `cms-hpt.txt` on every run rather than caching MRF URLs.
- **Intermountain refreshes by region, not all at once:** roughly Aug for Utah and Idaho, Mar for Colorado and Montana, with ad hoc updates for single hospitals such as St. George in Oct. A collector polling monthly with conditional GET (`If-Modified-Since`) would catch these.
- **Intermountain's hospital footprint is UT, ID, CO and MT only.** Its Nevada, Wyoming and Kansas presence must be non-hospital sites (clinics or virtual care), because no hospital there appears in its `cms-hpt.txt`.

### Gaps
- **The price transparency page itself was not read.** I could not load the page the user named (`.../locations/intermountain-medical-center/about/price-transparency`). That means I could not confirm its exact text, link labels, terms-of-use or disclaimer wording, or whether any accept-terms interstitial appears for browser users. None is evident for automated `mrf-url` access.
- **The vendor behind "hospital-price-estimates" is unverified.** The page was fetched by a crawler but its content was not saved, and I could not load it. It might be a Cedar, Epic MyChart, Experian or in-house tool.
- **Compressed ZIP size for IMC is unknown.** No Content-Length is sent and no crawler recorded the byte count. The user's ~207 MB is the unzipped CSV.
- **Wide vs tall layout for the other Intermountain hospitals is unverified.** The user saw wide for IMC, and an older Trilliant snippet said wide for Sanpete.

---

## Q2. Survey of 30+ hospitals: discovery, hosting, formats, sizes, dates, barriers

### Takeaway
Of about 49 hospitals checked (big systems, academic centers, children's, critical access/rural, independents, and Colorado and Texas facilities), almost all now publish a `cms-hpt.txt` and **CMS template v3.0.x**. Practice still varies widely:
- **Hosting:** the hospital's own CMS (Sitecore, AEM, Drupal, WordPress), cloud blob storage (Azure, S3), or a vendor domain (Hospital Price Index, PARA, Panacea, Hyve, ClaraPrice, HospitalPriceDisclosure.com).
- **Format:** CSV, JSON, or ZIP-wrapped.
- **Size:** from 2 MB for a rural hospital to 33–37 GB CSVs at academic centers.
- **Barriers:** HTTP 403 bot blocking on the `cms-hpt.txt` of several brand-name systems (Mayo, Johns Hopkins, Banner, AdventHealth, Baptist San Antonio/Tenet), a missing live `cms-hpt.txt` (Baylor Scott & White), and a Widen `robots.txt` disallow (CommonSpirit Colorado).

### Cited Findings

**Sources for the table:**
- M = [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv), [hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv), [hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv), [domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv). HEAD checks run 2026-12-07.
- T = [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv) and [nationwide-verification.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-verification.csv). Checks mostly Sept 2026.
- F = [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv). Full downloads, Oct 2026.

**How to read the table:**
- "Ver" is the CMS template version declared inside the file, as read by T.
- "LU" is the `last_updated_on` date declared inside the file.
- "→" shows a change between the Sept/Oct check (T/F) and the Dec check (M).
- Sizes are bytes as reported by Content-Length or a full download, shown in MB or GB.
- "Per-hosp" means one file per hospital (license/CCN). Almost all hospitals publish this way; exceptions are noted.

| # | Hospital (CCN, state, type) | System / segment | `cms-hpt.txt` (domain → result) | MRF host / URL pattern | Format | Ver | Size | In-file LU | Notes / barriers | Src |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Intermountain Medical Center (460010, UT, 520 beds) | Intermountain (regional non-profit) | intermountainhealth.org → redirect to `.../price-transparency.txt`, 33 entries | `intermountainhealthcare.org/-/media/.../942854057_intermountain-medical-center_standardcharges.ashx` (Sitecore) | ZIP → CSV (wide per user) | 3.0.0 | ZIP size n/a (no Content-Length); ~207 MB CSV unzipped (user) | 2026-08-05 | `.ashx` serves `application/x-zip-compressed`; Last-Modified 2026-08-31 | M,T |
| 2 | Primary Children's Hospital (463301, UT, children's) | Intermountain | same | 3 campus files (SLC, Lehi, Taylorsville) under one CCN | ZIP | 3.0.0 | n/a | 2026-08-05 | SLC file re-posted, Last-Modified 2026-10-23; T flagged header-name mismatch | M,T |
| 3 | Garfield Memorial (461333, UT, critical access, 15 beds) | Intermountain | same | `/-/media/...garfield-memorial-hospital...ashx` | ZIP | n/r | 3.6 MB | n/r | T's request failed; F downloaded | M,T,F |
| 4 | Saint Joseph Hospital, Denver (060028, CO) | Intermountain (ex-SCL) | same | `/sc10media/.../840417134_saint-joseph-hospital_standardcharges.ashx` | ZIP | 3.0.0 | 6.6 MB | 2026-03-22 | Colorado state-law hospital | M,T,F |
| 5 | St. Vincent Regional, Billings (270049, MT) | Intermountain (ex-SCL) | same | `/sc10media/...810232124_st-vincent-healthcare...ashx` | ZIP | 3.0.0 | n/a | 2026-03-22 | — | M,T |
| 6 | Medical City Dallas (450647, TX, 963 beds) | HCA Healthcare | medicalcityhealthcare.com → OK | `stctrprodsnsvc00455826e6.blob.core.windows.net/pt-final-posting-files/62-1682198_MEDICAL-CITY-DALLAS_standardcharges.json?si=dpx-pt-json-access-policy&spr=https&sv=2026-02-06&sr=c&sig=…` | JSON | 3.0.0 | 1,050.7 MB → 856.8 MB | 2026-03-01 → 2026-09-01 | Azure SAS tied to a stored access policy; Texas state-law hospital | M,T,F |
| 7 | HCA Florida Kendall (100209, FL) | HCA | hcafloridahealthcare.com → OK (131 entries in one file) | same HCA blob container, SAS | JSON | 3.0.0 | 447.5 MB | 2026-03-01 → 2026-09-01 | T once got HTTP 403 on this MRF; F and M succeeded | M,T,F |
| 8 | St. Joseph's Hospital & Medical Center, Phoenix (030024, AZ) | CommonSpirit (Dignity) | commonspirit.org → OK (72 entries) | `www.commonspirit.org/content/dam/.../941196203-1982733655_dignity-health_standardcharges.json` (Adobe AEM) | JSON | 3.0.0 | 81.4 MB | 2026-02-28 → 2026-09-30 | T's browser check was "client-blocked" | M,T,F |
| 9 | St. Anthony Hospital, Lakewood (060015, CO) | CommonSpirit Colorado | mountain.commonspirit.org / centura.org | `csdam.widen.net/content/<id>/original/840405257-1164430567_catholic-health-initiatives-colorado_standardcharges.csv` (Widen DAM) | CSV | 3.0.0 | 704.9 MB | 2026-02-04 | Widen's robots.txt disallows crawlers ([mrf-honest](https://github.com/ChelseaKR/mrf-honest/blob/master/docs/findings/what-one-origin-cost-2026-09-13.md)); M wrongly matched this CCN to a Dignity North State file | T,F |
| 10 | Ascension Seton Medical Center Austin (450056, TX) | Ascension | healthcare.ascension.org → OK (93 entries) | `healthcare.ascension.org/-/media/project/ascension/healthcare/price-transparency-files/tx-csv/741109643-1164526786_ascension-seton_standardcharges.csv` (Sitecore) | CSV | 3.0.0 | 257.4 MB | 2026-01-01 | HEAD refused (M used a 1-byte Range GET); T once received a 103-byte `text/html` reply | M,T,F |
| 11 | Trinity Health Ann Arbor (230156, MI) | Trinity Health | trinityhealthmichigan.org → OK | `hpt.trinity-health.org/383175878_st-joseph-mercy-ann-arbor_standardcharges.zip` | ZIP | 3.0.0 | 411.6 MB | 2026-03-31 | File name still uses the old "St. Joseph Mercy" name; T flagged header mismatch | M,T,F |
| 12 | Saint Alphonsus RMC, Boise (130007, ID) | Trinity Health | saintalphonsus.org → OK | `hpt.trinity-health.org/820200895_...boise_standardcharges.zip` | ZIP | 3.0.0 | 308.5 MB → 283.3 MB | 2026-03-31 (Sept) | Re-posted, Last-Modified 2026-11-16; source page is the "price-estimator" page | M,T |
| 13 | Harper University Hospital (230104, MI) | Tenet (DMC) | dmc.org → OK | `mrfs.hyvehealthcare.com/TenetHealth/272844767-1427360700_vhs-harper-hutzel-hospital-inc_standardcharges.json` | JSON | 3.0.0 | 138.0 MB | 2026-09-02 | Content-Type `application/force-download` | M,T |
| 14 | Baptist Medical Center, San Antonio (450058, TX, 1,807 beds) | Tenet | baptisthealthsystem.com → **HTTP 403** (M and T) | Hyve: `mrfs.hyvehealthcare.com/TenetHealth/760714523-1598744856_vhs-san-antonio-partners-llc_standardcharges.json` (F) | JSON | n/r | n/r | n/r | Pointer blocked by bot protection; Texas state-law hospital | M,T,F |
| 15 | Providence St. Vincent (380004, OR) | Providence | providence.org → OK | `pricetransparency.providence.org/oregon/live/930386929_..._standardcharges.json` | JSON | 3.0.0 | 210.0 MB | 2026-04-01 | — | M,T |
| 16 | Kaiser Foundation Hospital Oakland/Richmond (050075, CA) | Kaiser Permanente | healthy.kaiserpermanente.org → OK | `/content/dam/kporg/final/documents/health-plan-documents/coverage-information/machine-readable/941105628-oakland-medical-center-standard-charges-ncal-en.csv` (AEM) | CSV | **3.0.1** | n/a (no Content-Length) | 2026-04-01 | Not the CMS naming convention; Last-Modified 2026-12-04; T flagged "template review"; T's browser check "client-blocked" | M,T |
| 17 | Advocate Christ Medical Center (140208, IL) | Advocate Health | advocatehealth.com → OK | `sthpiprd.blob.core.windows.net/machine-readable-files/11263/362169147_advocate-christ-medical-center_standardcharges.csv` (Hospital Price Index) | CSV | 3.0.0 | 147.5 MB → 149.6 MB | 2025-11-04 → 2026-11-03 | Annual refresh | M,T,F |
| 18 | Atrium Health Carolinas Medical Center (340113, NC) | Advocate Health (Atrium) | atriumhealth.org → OK | HPI blob `/11170/561398929-1295789907_carolinas-medical-center_standardcharges.csv` | CSV | 3.0.0 | 2,879.6 MB → **4,137.4 MB** | 2025-12-04 → 2026-10-29 | Grew 44% between versions | M,T |
| 19 | UPMC Presbyterian Shadyside (390164, PA) | UPMC | upmc.com → OK | `dam.upmc.com/-/media/upmc/locations/hospitals/documents/cdm-json-files/250965480_upmc-presbyterian-shadyside_standardcharges.csv?` | CSV | 3.0.0 | 309.1 MB → 326.8 MB | 2026-03-06 → 2026-10-08 | Trailing `?` in the URL; folder named "cdm-json-files" holds CSVs | M,T |
| 20 | Massachusetts General (220071, MA) | Mass General Brigham | massgeneralbrigham.org → OK | `www.massgeneralbrigham.org/price-transparency/042697983_Massachusetts-General-Hospital_StandardCharges.zip` | ZIP | 3.0.0 | 3.75 MB | 2026-03-27 | T recorded the exact route as "transport-unresolved" (needed manual recheck) | M,T |
| 21 | Cleveland Clinic main campus (360180, OH) | Cleveland Clinic | my.clevelandclinic.org → OK | `clevelandclinic.pt.panaceainc.com/MRFDownload/clevelandclinic/clevelandclinic` (Panacea; no file extension) | ZIP | 3.0.0 | 48.9 MB | 2026-06-16 | No Last-Modified header | M,T |
| 22 | Mayo Clinic Hospital, Rochester (240010, MN, 2,059 beds) | Mayo Clinic | mayoclinic.org → **HTTP 403** to M; T retrieved | `mcorgstatic.blob.core.windows.net/cms-price/410944601_mayo-clinic-hospital-rochester_standardcharges.csv` | CSV | 3.0.0 | **13,350.6 MB** | 2026-08-14 | Pointer blocked for identified bots; CSV served as `application/vnd.ms-excel` | M,T,F |
| 23 | NYU Langone Hospitals (330214, NY) | NYU Langone | nyulangone.org → OK | `standard-charges-prod.s3.amazonaws.com/pricing_files/133971298-1801992631_nyu-langone-tisch_standardcharges.csv` | CSV | 3.0.0 | 482.3 MB (Tisch); about 480–520 MB per campus | 2026-01-01 | **5 campus files under one CCN**; Last-Modified 2026-03-13 | M,T |
| 24 | Johns Hopkins Hospital (210009, MD) | Johns Hopkins | hopkinsmedicine.org → **HTTP 403** (M); T's browser hit ERR_BLOCKED_BY_CLIENT | Earlier: `jhm-web-assets.s3.amazonaws.com/hopkinsmedicine/prod/charge-fees/520591656_JohnsHopkinsHospital_standardcharges.(csv)` | CSV | **2.2.0** (Sept) | 11.7 MB | 2025-07-01 | Current file not verified; F mapped this CCN to a Howard County file (a mismatch) | M,T,F |
| 25 | CPMC Van Ness (050047, CA) | Sutter Health | sutterhealth.org → OK | `edge.sitecorecloud.io/sutterhealt962c-.../media/Project/SutterHealth/.../940562680-1740348929_california-paci…csv` (Sitecore XM Cloud edge) | CSV | 3.0.0 | 16.9 MB | 2026-04-01 | HEAD refused; Range GET returned 206 | M,T |
| 26 | Banner – University Medical Center Phoenix (030002, AZ) | Banner Health | bannerhealth.com → **HTTP 403** to M; T got it on manual recheck | `images.pricetransparency.healthcare/public-mrfs/banner/270036499_banner-university-medical-center-phoenix_standardcharges.csv` (F) | CSV | 3.0.0 | 141.2 MB | 2026-03-02 | Hosted on the pricetransparency.healthcare vendor domain | M,T,F |
| 27 | Baylor Scott & White Medical Center – Temple (450054, TX) | BSW | bswhealth.com → **HTTP 404 live** (Dec); M used an Internet Archive copy from 2026-09-23 | `wadcdn.azureedge.net/bswhealth/com/siteassets/pricing-transparency/741166904_baylor-scott--white-medical-center--temple_standardcharges.csv` | CSV | 3.0.0 | 651.8 MB → 673.3 MB | 2026-06-13 → 2026-10-30 | Two files under one CCN (Medical Center plus Pavilion); served as `application/vnd.ms-excel`; Texas state-law hospital | M,T,F |
| 28 | North Shore University Hospital (330106, NY) | Northwell | northwell.edu → OK | `www.northwell.edu/sites/northwell.edu/files/machine-readable-files/North_Shore_University_Hospital_StandardCharges.zip` (Drupal) | ZIP | 3.0.0 | 31.0 MB | 2026-03-31 | No EIN in the file name; T's browser hit a "challenge" | M,T |
| 29 | University of Utah Hospital (460009, UT) | U of U Health (academic) | healthcare.utah.edu → OK | `md.utah.edu/pricing/876000525_UNIVERSITY-OF-UTAH-HOSPITAL-AND-CLINICS_standardcharges.csv` | CSV | 2.0.0 (Sept) → n/r | **43,594 MB → 33,724 MB** | 2025-07-01 → 08/26/2026 | One of the two largest US hospital MRFs; was stale and v2 in Sept | M,T |
| 30 | University of Kansas Hospital (170040, KS) | UKHS (academic) | kansashealthsystem.com → OK | `ukhspricetransparency.blob.core.windows.net/ukhs-price-transparency/48-1201402_TheUniversityOfKansasHealthSystemKansasCityCampus_standardcharges.csv` | CSV | 3.0.0 | **36,780 MB** (F, full download) | 2026-04-08 | Largest file found; T's manifest recorded 1.13 GB (conflicts with F and M) | M,T,F |
| 31 | Children's Hospital Colorado (063301, CO, children's) | independent children's | childrenscolorado.org → OK | HPI blob `/8432/840166760-1336245828_childrens-hospital-colorado_standardcharges.csv`; source page `search.hospitalpriceindex.com/hpi2/machineReadable/ChildrensHospitalDenverMetro/8432` | CSV | 3.0.0 | 1,014.9 MB | 2026-04-17 | Colorado state-law hospital | M,T,F |
| 32 | University of Colorado Hospital (060024, CO) | UCHealth | uchealth.org → OK (80 entries) | HPI blob `/8086/841179794_...` | CSV | 3.0.0 | 436.8 MB → 426.5 MB | 2025-11-01 → 2026-11-23 | Annual refresh; Colorado | M,T,F |
| 33 | Denver Health (060011, CO, safety net) | public authority | denverhealth.org → OK | HPI blob `/7840/841343242_denver-health-and-hospital-authority_standardcharges.csv` | CSV | 3.0.0 | 201.1 MB | 2026-04-30 | Colorado | M,T,F |
| 34 | Texas Children's Hospital (453304, TX, children's) | Texas Children's | texaschildrens.org → OK | `www.texaschildrens.org/sites/tc/files/uploads/documents/741100555_texas-childrens-hospital_standardcharges.zip` (Drupal) | ZIP | 3.0.0 | 40.4 MB | 2026-03-05 | Source page is the "cost-estimate" page; Texas | M,T,F |
| 35 | Parkland Health (450015, TX, public) | county hospital district | parklandhealth.org → **TLS certificate error** (M) | `www.parklandhealth.org/Uploads/Public/Documents/PDFs/Reports-Discolures/2026/price%20transparency/756004221_parkland-health_standardcharges.csv_10162026.zip` | ZIP | 3.0.0 | 16.0 MB → 15.6 MB | 2026-05-29 (Sept) | File name includes a release date, so the URL changes each release; Texas | M,T,F |
| 36 | Memorial Hermann – Texas Medical Center (450068, TX) | Memorial Hermann | memorialhermann.org → OK | `memorialhermann.org/-/media/.../741152597_memorial-hermann-texas-medical-center_standardcharges.ashx` (Sitecore) | CSV | 3.0.0 | 36.1 MB | 2026-04-01 | `.ashx` serves CSV; no Last-Modified; Texas | M,T |
| 37 | Boston Children's (223302, MA, children's) | Boston Children's | childrenshospital.org → OK | `www.childrenshospital.org/sites/default/files/cms-hpt/comp-2026/04-2774441_Boston-Childrens-<Campus>_StandardCharges.json` | JSON | 3.0.0 | 70.7–131.9 MB per campus | 2026-04-01 | **8 campus files under one CCN** | M,T |
| 38 | Children's Hospital of Philadelphia (393303, PA) | CHOP | chop.edu → OK | `media.chop.edu/data/files/finance/23-1352166_ChildrensHospitalofPhiladelphia_standardcharges.csv` | CSV | 3.0.0 | 62.2 MB | 2025-12-31 | — | M,T |
| 39 | AdventHealth Orlando (100007, FL, 3,289 beds) | AdventHealth | adventhealth.com → **HTTP 403** live; M used an Internet Archive copy from 2026-09-23 | `HospitalPriceDisclosure.com/download.aspx?pi=A7H2v*_*svHhuGAp2wfaahGA*-*` | JSON | 3.0.0 | 36.6 MB | 2026-04-01 | Opaque token URL containing literal `*`; one file for a multi-campus CCN | M,T,F |
| 40 | Arbuckle Memorial (371328, OK, critical access) | independent rural | arbucklehospital.com → OK | `secure.claraprice.net/price-transparency/YLXD-1717180149061/machine-readable/731312311_arbuckle-memorial-hospital_standardcharges.json` | JSON | not parsed | 7.7 MB (T) vs 13.1 MB (F) | n/r | ClaraPrice sends no Content-Length; T could not match the header | M,T,F |
| 41 | Abbeville Area Medical Center (421301, SC, critical access) | community (Self Regional contact) | abbevilleareamc.com → OK | `hospitalpricetransparencyfiles.com/abbeville-area-medical-center/576000003_Abbeville-Area-Medical-Center_standardcharges.csv` | CSV | 3.0.0 | 177.1 MB | 2026-03-30 | Large for a 25-bed hospital | M,T,F |
| 42 | Gunnison Valley Hospital (061320, CO, critical access) | independent rural | gunnisonvalleyhealth.org → OK | `apps.para-hcfs.com/PTT/FinalLinks/Reports.aspx?dbName=dbGVHGUNNISONCO&type=CDMWithoutLabel&fileType=CSV` (PARA) | CSV (generated on request) | 3.0.0 | n/r | 2026-07-10 | M's Python client failed TLS verification on PARA; Colorado | M,T |
| 43 | Rio Grande Hospital (061301, CO, critical access) | independent rural | riograndehospital.org → OK | `riograndehospital.pg.revenuemasters.com/cdm-files/841276376_rio-grande-hospital_standardcharges.csv` (RevenueMasters) | CSV | n/r | 6.6 MB | 11/6/2026 | Date written M/D/YYYY; Colorado | M |
| 44 | Childress Regional (450369, TX, rural) | independent | childresshospital.com → **TLS certificate error** (M) | `app.box.com/shared/static/idaj4kayga2m0z48lpesfdfsnmcml1yp.csv` | CSV | 3.0.0 | 2.3 MB | 2026-02-01 | Box share link; HEAD refused; Texas | M,T,F |
| 45 | Hurley Medical Center (230132, MI, public) | independent public | hurleymc.com → OK | `www.hurleymc.com/files/patients-and-visitors/386005601_hurley-medical-center_standardcharges.csv` | CSV | 3.0.0 | 3,638.7 MB → 3,682.4 MB | 2026-03-23 → 11/24/2026 | Very large for 383 beds | M,T,F |
| 46 | Community Hospital East (150074, IN) | Community Health Network | ecommunity.com → OK | `media.ecommunity.com/PricingTransparency/Community_Hospital_East.csv` | CSV | 3.0.0 | **7,796.5 MB** | 2025-12-16 | Not the CMS naming convention | M,T |
| 47 | Mercy Hospital of Buffalo (330279, NY) | Catholic Health (Buffalo) | chsbuffalo.org → OK | `www.chsbuffalo.org/wp-content/uploads/2026/09/16-0756336_Mercy-Hospital-of-Buffalo_StandardCharges.csv` (WordPress) | CSV | 2.0.0 (2025 file) → 3.0.0 | 5,031.8 MB → **8,467.5 MB** | 2025-02-25 → 04/01/2026 | WordPress `/YYYY/MM/` path changes on every upload | M,T,F |
| 48 | Northwestern Memorial (140281, IL) | Northwestern Medicine | nm.org → OK | `www.nm.org/site_data/370960170_northwestern-memorial-hospital_standardcharges.json` | JSON | 3.0.0 | **5,019.5 MB** | 2026-04-01 | Largest JSON found | M,T,F |
| 49 | Memorial Sloan Kettering (330154, NY, cancer) | independent specialty | mskcc.org → OK | `www.mskcc.org/hpt/<n>/131924236_memorial-hospital-for-cancer-and-allied-diseases-<site>_standardcharges.json` | JSON | n/r | n/a (no Content-Length) | 2026-12-01 | 18 location entries under one CCN; Last-Modified 2026-12-02 | M |

**Other per-hospital observations**
- **One file per hospital is the norm.** Among Moqri's matched files, 4,833 MRF URLs map to exactly one CCN, 93 map to two, and 9 map to three or more. The largest is a New York OMH state psychiatric file covering 14 CCNs. On the other side, 4,615 CCNs have one MRF and about 186 have two or more (multi-campus CCNs such as NYU Langone, Boston Children's and MSK) — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **System-wide `cms-hpt.txt` files are common.** Most files are small, but large ones exist — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv):
  - Of 2,653 parsed `cms-hpt.txt` files, 1,914 have one entry and 166 have ten or more.
  - Largest by entries: encompasshealth.com 186, hcafloridahealthcare.com 131, healthcare.ascension.org 93, adventhealth.com 87, uchealth.org 80, mercy.net 73, commonspirit.org 72.
- **Crawl datasets mis-attribute files to hospitals.** These are concrete examples, not exceptions:
  - FH bot assigns Intermountain Medical Center's CCN the LDS Hospital file and Johns Hopkins Hospital's CCN a Howard County file — [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv)
  - Moqri assigns St. Anthony (CO) a Dignity North State file, Northwestern Medical Center (VT) the Northwestern Memorial file, and a Minnesota behavioral hospital the Indianapolis Community Hospital East file — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)

### Inferences
- **Collector design has to include identity verification.** Name matching across `cms-hpt.txt` location names, CMS names and file names is unreliable. Match on the in-file `hospital_name`, address, license number and CCN/NPI fields (v3 includes these), not on URL or filename.
- **Range-GET is a required capability.** Several big systems refuse HEAD (Ascension, Sutter, Box, Craneware), so "HEAD then GET" fails.
- **Bot blocking falls on the pointer, not the data.** Brand-name systems (Mayo, Hopkins, Banner, AdventHealth, Tenet's Baptist San Antonio) block identified bots on the `cms-hpt.txt` while the MRF host (Azure blob, S3, vendor CDN) is usually open. A collector can often get the data by keeping last-known MRF URLs and checking archive copies of the pointer.
- **Sizes vary by more than four orders of magnitude** (2 MB to 37 GB), and size does not track bed count: Hurley (383 beds) publishes 3.6 GB, while AdventHealth Orlando (3,289 beds) publishes 36.6 MB. Plan for streaming parsers and per-file disk budgets.

### Gaps
- **Wide vs tall layout per hospital is not captured** by any of the datasets I could reach. It is known only for IMC (wide, user-confirmed).
- **Consumer-tool vendors for most rows are unverified.** Pages could not be loaded. Rows whose source page is on a vendor domain (HPI, PARA, ClaraPrice, HospitalPriceDisclosure.com) are covered in Q3.
- **Sizes marked n/a lack Content-Length.** These include Kaiser, MSK and the Intermountain ZIPs; nobody published a full-download byte count for them.
- **Johns Hopkins, Baptist San Antonio, MSK and Rio Grande** have no confirmed current schema version.
- **Wyoming, Nevada and Kansas Intermountain hospitals:** none exist in the pointer file. Whether any Intermountain-affiliated hospital in those states is licensed under another name was not checked.

---

## Q3. Third-party vendors: who hosts MRFs and builds consumer tools, URL patterns, rough market share

### Takeaway
Vendors with their own hosting domains are easy to fingerprint by URL. Among 4,994 CCNs with an MRF URL in Moqri's catalog, vendor-hosted shares are roughly:

| Vendor | CCNs | Share |
|---|---|---|
| PARA HealthCare Analytics | 322 | 6.4% |
| Hospital Price Index | 296 | 5.9% |
| HospitalPriceDisclosure.com | 205 | 4.1% |
| Panacea | 152 | 3.0% |
| ClaraPrice | 102 | 2.0% |
| Hyve Healthcare | 100 | 2.0% |
| Craneware | 90 | 1.8% |
| Others (each under 1.5%) | — | — |

The majority of hospitals self-host on WordPress, Sitecore, Adobe AEM, Drupal or Azure/S3 storage. That hides whichever vendor generated the file (for example Experian, FinThrive or Epic-generated files), so these shares are a floor for hosting vendors and say nothing about file-generation vendors. Epic MyChart, Experian, Waystar, Cedar, MDsave, FinThrive and Ensemble never appear as MRF hosts.

### Cited Findings

**Counts by URL pattern.** These count distinct CCNs whose `mrf_url` or `source_page_url` matches the pattern, out of 4,994 CCNs with an MRF URL, using Moqri's Dec 2026 catalog. A second count from the FH bot's Oct 2026 list (`mrf_url` only, 4,175 hospitals with a URL) is shown where available — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv); [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv)

| Vendor (identity basis) | URL pattern(s) for crawlers | CCNs (Moqri) | Distinct `cms-hpt.txt` domains | FH bot count | Example clients |
|---|---|---|---|---|---|
| PARA HealthCare Analytics (HFMA) | MRF: `https://apps.para-hcfs.com/PTT/FinalLinks/Reports.aspx?dbName=db<CODE>&type=CDMWithoutLabel&fileType=CSV`. Consumer page: `apps.para-hcfs.com/PTT/FinalLinks/<Hospital>_V2.aspx` or `_V3.aspx` | 322 | 284 | 264 | Baptist Health KY, FMOL, Rush, Monument Health, Sinai Chicago, many critical access hospitals |
| Hospital Price Index (HPI) | MRF: `https://sthpiprd.blob.core.windows.net/machine-readable-files/<id>/<EIN[-NPI]>_<name>_standardcharges.csv`. Consumer and source page: `search.hospitalpriceindex.com/hpi2/machineReadable/<Name>/<id>` or `search.hospitalpriceindex.com/<id>`. The same numeric `<id>` appears in both, e.g. Children's Colorado 8432 | 296 | 109 | 256 | PAM Health, Sanford, UnityPoint, UCHealth, Aurora, University Hospitals, Atrium, Advocate, Munson, Froedtert, Broward, Children's Colorado, Denver Health |
| HospitalPriceDisclosure.com (operator unverified) | MRF: `https://hospitalpricedisclosure.com/download.aspx?pi=<token>[&f=<token>]` (tokens contain literal `*`, `*_*`, `*-*`); also `Download.aspx?pxi=`. Consumer page: `/Default.aspx?ci=<token>` | 205 | 63 | 138 | Kindred, AdventHealth, SSM Health, Baptist Health AL, Phoebe, Freeman, Keck |
| Panacea Healthcare Solutions | `https://<client>.pt.panaceainc.com/MRFDownload/<client>/<facility>` (no file extension; ZIP, CSV or JSON) | 152 | 72 | 139 | Cleveland Clinic, NYC Health + Hospitals, UF Health, Gundersen, LVHN, Erlanger, Riverside, Baptist Health (several) |
| ClaraPrice | `https://secure.claraprice.net/price-transparency/<ID>/machine-readable/<EIN>_<name>_standardcharges.json`. Consumer page: `/price-transparency/<slug>` | 102 | 98 | 81 | Small and critical access hospitals (OK, CA, CO, SC, etc.) |
| Hyve Healthcare | `https://mrfs.hyvehealthcare.com/<Client>/<EIN[-NPI]>_<name>_standardcharges.(json/csv)` (Content-Type `application/force-download`) | 100 | 70 | 117 | Tenet (`/TenetHealth/`), Emerus microhospitals (`/Emerus/`), RWJBarnabas, Covenant Health, Catholic Health LI, BSW joint ventures |
| Craneware | `https://apim.services.craneware.com/api-pricing-transparency/api/public/<32-hex>/charges/mrf` (HEAD refused; GET serves `text/csv` or `application/zip`) | 90 | 63 | 71 | Shriners Children's, PeaceHealth, Cape Fear Valley, SGMC, Arkansas Children's, UAMS |
| hospitalpricetransparencyfiles.com plus ezcost.info (same client list, so likely one vendor; identity unverified) | MRF: `https://hospitalpricetransparencyfiles.com/<hospital-slug>/<EIN>_<Name>_standardcharges.csv`. Consumer page: `https://ezcost.info/<hospital-slug>` | 71 (files) / 41 (ezcost pages) | 59 / 40 | 74 / 0 | ThedaCare, Carrus, Self Regional affiliates, Gonzales, Ashley County MC |
| RevenueMasters | `https://<hospital>.pg.revenuemasters.com/cdm-files/<EIN>_<name>_standardcharges.csv` | 40 | 34 | 35 | Mon Health, LECOM, Astria, Pagosa Springs, Rio Grande (CO) |
| pricetransparency.healthcare (operator unverified) | Consumer: `https://pricetransparency.healthcare/<hospital>/charges/`. MRF: `images.pricetransparency.healthcare/public-mrfs/<client>/...` | 26 | 20 | 45 | Banner (in F), Hudson Regional, Hawaii hospitals, Artesia General |
| Elevate Patient Financial Solutions | `rca.elevatepfs.com/ptapp/api/cdm/export/oneclick?recno=<hash>` (some over plain http, port 80, with timeouts) | 19 | 11 | 20 | Bacon County and other rural hospitals |
| "Marlin" charge-management S3 bucket (operator unverified) | `https://s3.amazonaws.com/ycubaa-production-marlin-1-charge-management-public/facilities/<uuid>/<EIN>_<NAME>_standardcharges.(zip/csv)` | 18 | 18 | 11 | Adams County Regional, Bertrand Chaffee, behavioral hospitals |
| Clear Fork Digital | `pricetransparency.clearforkdigital.com/machine-readable-files?facilityId=<n>` | 15 | 11 | 0 | Texas rural hospitals (e.g., Childress source page) |
| Turquoise Health (hospital product) | `https://tq-consumer-static-prd.turquoise.health/consumer-downloads/machine-readable-files/<EIN>_<name>_standardcharges...` | 10 | 6 | 7 | Cameron Memorial and others |
| Inmediata (Puerto Rico) | MRF: `hpt.inmediata.com/?handler=DF&d=<GUID>`. Page: `hpt.inmediata.com/index?h=<GUID>` | 8 | 4 | 12 | Hospital Damas and others |
| Cleverley + Associates | `https://cleverleypteusstatic.blob.core.windows.net/readable/<EIN>_<name>_standardcharges.json` | 0 in M | — | 1 | Archbold Memorial (GA) ([FH bot data](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/tree/main/data)) |
| Clariti Health | `clariti-health.com/csp/clariti/QuotableService.csp?orgKey=...` (file obtained by clicking a JavaScript download button) | 2 | 2 | 5 | Arkansas Surgical Hospital ([FH bot data](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/tree/main/data)) |

- **System-owned hosts behave like vendors** — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv); [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv):
  - HCA's Azure container `stctrprodsnsvc00455826e6.blob.core.windows.net/pt-final-posting-files/` serves 157 CCNs across 39 `cms-hpt.txt` domains.
  - UHS's CDN `uhsfilecdn.eskycity.net/<division>/` serves 145 CCNs.
  - Trinity Health uses `hpt.trinity-health.org/`.
  - Providence uses `pricetransparency.providence.org/<region>/live/`.
  - Ardent uses `cdn.ardenthealthservices.com/price-transparency/`.
  - Encompass Health uses `edge.sitecorecloud.io/encompasshee178-…/` (186 entries).
- **Website platform fingerprints** (CCNs) — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv):

  | Platform / storage | Pattern | CCNs |
  |---|---|---|
  | WordPress | `/wp-content/uploads/` | 589 |
  | Sitecore | `/-/media/`, `.ashx`, `sitecorecloud.io`, `sc10media` | 561 |
  | Any Azure Blob | `blob.core.windows.net` | 502 |
  | Adobe AEM | `/content/dam/` | 215 |
  | Drupal | `/sites/<x>/files/` | 167 |
  | Any S3 | `amazonaws.com` | 56 |
  | Azure CDN / Front Door | `azureedge.net`, `azurefd.net` | 34 |
  | Box shared links | `app.box.com/shared/static/` | 25 |
  | CloudFront | `cloudfront.net` | 13 |
  | Google Drive | — | 6 |
  | Dropbox | — | 3 |

- **Vendor-hosted source pages are where consumer tools live.** The most common off-domain `source_page_url` hosts in `cms-hpt.txt` are: search.hospitalpriceindex.com (522 entries), apps.para-hcfs.com (277), hospitalpricedisclosure.com (224), secure.claraprice.net (116), pricetransparency.healthcare (56), ezcost.info (45), pricetransparency.clearforkdigital.com (44), hpt.inmediata.com (28), cdmpricing.com (22), and HCA's consumer domain yourcareeverywhere.com (17) — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv)
- **888 of 8,505 `cms-hpt.txt` entries point their source page at an estimator-style page.** These URLs contain "estimat", "price-tool", "shoppable" or "mychart". Examples: Northwell `/billing-and-insurance/price-estimator-tools`, Covenant Health `/price-estimation/`, Ochsner `/estimates`, Aspirus `/price-estimate`, MercyOne `/price-estimator`, BSW `/estimate-your-cost-care/`, SSM Health `/price-estimate/price-transparency`, Texas Children's `/cost-estimate` — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv)
- **Epic MyChart guest estimates do appear as consumer tools.** Freeman Medical Center (SD), a critical access hospital, links an Epic `mychartconnectsites.org/MyChartConnect/GuestEstimates/SelectLocation?svcArea=…` estimator but had no findable MRF — [FH bot missing-hospitals report](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/reports/watch/missing-hospitals-2026-12-07.csv)
- **PARA's tool pages double as the consumer display.** A hospital page linking a "PARA-hosted cost estimator" is typical: Petersburg Medical Center (AK) links a 2023 PDF and a PARA estimator but no MRF — [FH bot missing-hospitals report](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/reports/watch/missing-hospitals-2026-12-07.csv)
- **PARA files are produced by a JavaScript tool.** The tool's page script maps a control to the `dbName` key, for example `dbAMCANTHONYKS`; requests with the wrong key returned HTTP 500 — [Tracker browser reviews](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-browser-reviews.json)

### Inferences
- **Fingerprint vendors by host.** `sthpiprd.blob.core.windows.net` is HPI's storage: it always pairs with a `search.hospitalpriceindex.com` source page carrying the same numeric facility ID.
- **Market-share proxy.** By hospitals served via vendor-owned hosting, PARA leads by count of small hospitals (284 distinct domains), and HPI leads among large systems (Atrium/Advocate, UCHealth, Sanford, UnityPoint, University Hospitals).
- **File-generation vendors are invisible in URLs.** Many large systems that self-host probably buy software from vendors whose names never appear in the URL (Experian Health, FinThrive, Craneware on-prem, Epic, Oracle Health). Use the in-file `tool`/metadata fields, where present, to identify them.
- **Consumer estimators split into three families:**
  - EHR-native guest estimates (Epic MyChart, `mychartconnectsites.org`).
  - Vendor-hosted shoppable-service pages (PARA PTT, HPI search, ClaraPrice, ezcost.info, pricetransparency.healthcare, HospitalPriceDisclosure Default.aspx, Clear Fork).
  - Hospital-branded estimator pages on the system's own domain. Their vendor can only be identified by loading the page.

### Gaps
- **No KLAS or independent market-share figures.** WebSearch was exhausted, so I found no KLAS Research report or vendor press release with market share.
- **Vendor identities behind four domains are unverified:** HospitalPriceDisclosure.com, hospitalpricetransparencyfiles.com/ezcost.info, pricetransparency.healthcare and the "Marlin" S3 bucket.
- **Experian Health, Waystar, Cedar, MDsave/Patient Price Information, FinThrive, Ensemble, VisitPay, Oracle Health and Cleverley** have no confirmed presence as MRF hosts in these crawls. Their consumer estimator footprint could not be measured.

---

## Q4. Master list of US hospitals and public crawls of `cms-hpt.txt` / MRF URLs

### Takeaway
No official list pairs hospitals with websites or MRF URLs. Build the roster from the **CMS Provider of Services (POS) hospital extract** (6,166 active Medicare-certified hospitals in Q3 2026) rather than Hospital General Information (5,435 rows, missing rehab and LTCH). Then discover websites from Wikidata, OpenStreetMap, health-system rules and open crawl repos. Several open GitHub crawls already publish `cms-hpt.txt` entries and MRF URLs, with Moqri-Lab/hospitals the most complete and most recent (weekly, Dec 2026).

### Cited Findings
- **POS file roster.** Moqri builds its roster from the CMS POS file "Hospital_and_other.DATA.Q3_2026.csv", filtered to `PRVDR_CTGRY_CD == "01"`, with `PGM_TRMNTN_CD` = 00 for active certifications.
  - It counts 6,166 active hospitals, of which 5,845 are covered by the price transparency rule and 321 are exempt (federal, plus some state psychiatric hospitals).
  - Its registry file flags 173 rows as `hpt_exempt`, an internal inconsistency worth noting.
  - CSV URL: `https://data.cms.gov/sites/default/files/2026-10/e5a8afbb-a1f4-4d3b-bdb9-3968e194da0e/Hospital_and_other.DATA.Q3_2026.csv`.
  - Sources: [Moqri README](https://github.com/Moqri-Lab/hospitals/blob/main/README.md); [Moqri registry/hospitals.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/registry/hospitals.csv)
- **Hospital General Information (data.cms.gov dataset `xubh-q36u`, July 2026) has 5,435 rows.** By type: Acute Care 3,094; Critical Access 1,386; Psychiatric 632; VA 132; Children's 94; Rural Emergency 49; DoD 32; Dedicated Cancer 11; Long-term 5. Moqri notes it omits rehab and long-term acute care hospitals, so it uses it only to clean names — [Moqri HGI copy](https://github.com/Moqri-Lab/hospitals/blob/main/data/cms/hospital_general_information.csv); [Moqri README](https://github.com/Moqri-Lab/hospitals/blob/main/README.md); [CMS dataset](https://data.cms.gov/provider-data/dataset/xubh-q36u)
- **"No official source lists hospital websites."** Moqri sources domains from health-system rules, Wikidata P856 (CC0), OpenStreetMap `website` tags (ODbL), DoltHub/TPAFS hostnames (CC BY-SA 4.0) and nathansutton/hospital-price-transparency (Apache-2.0). A domain is accepted only if its live `cms-hpt.txt` lists a matching hospital name — [Moqri README](https://github.com/Moqri-Lab/hospitals/blob/main/README.md)
- **Moqri-Lab/hospitals (MIT; CMS data public domain).**
  - Found a `cms-hpt.txt` for 4,999 of 6,166 CCNs; about 130 came from Internet Archive copies when the live site refused or lacked the file.
  - Publishes `data/catalog.csv` (one row per hospital × price file, with format, size, Last-Modified and in-file `last_updated_on`), raw `hpt_txt_entries.csv` (8,505 entries from 2,653 TXT files), a CCN-to-EIN crosswalk, and a weekly GitHub Action.
  - Site: moqri-lab.org/hospitals.
  - Sources: [Moqri README](https://github.com/Moqri-Lab/hospitals/blob/main/README.md); [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **anthonyisnotadev/cms-hpt-tracker.** Covers the full 5,419-hospital CMS roster. As of 2026-10-02: 3,369 active verification claims and 512 unresolved investigations. It publishes `manifest.csv` with the CMS template version, bytes and in-file dates, plus per-hospital evidence. Live site: mrf.anthonyisnota.dev — [Tracker README](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/README.md)
- **files.healthcare price-files bot.**
  - Covers 6,011 hospitals on CMS's list (VA/DoD excluded), checked about weekly with broken links retried daily.
  - Keeps original files compressed and copies them to the Internet Archive.
  - Publishes a "missing hospitals" watch list. The 2026-12-07 list has 867 hospitals: 526 "no price file found", 285 "link broken", 56 "not a price file".
  - Sources: [FH bot README](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/README.md); [FH bot missing-hospitals 2026-12-07](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/reports/watch/missing-hospitals-2026-12-07.csv)
- **The DoltHub/TPAFS dataset is stale.** The hospital MRF link list used as a seed by Hospital Ledger has 7,199 rows, all with an `entry_date` in 2022 (before the CMS template). 4,065 rows have no file format; listed formats include XLSX (1,051) and XML (36), which are no longer valid. The upstream repo's last commit was 2023-11-05 — [hospital-ledger TPAFS seed](https://github.com/barkleesanders/hospital-ledger/blob/main/seed/tpafs_hospital_mrf_links.csv); [TPAFS/transparency-data](https://github.com/TPAFS/transparency-data)
- **Other open efforts found on GitHub:**
  - nathansutton/hospital-price-transparency, a "git scraping" crawler last pushed 2026-01-29 — [GitHub](https://github.com/nathansutton/hospital-price-transparency)
  - barkleesanders/hospital-ledger, a 15,269-row MRF scoreboard that also ships a CMS HPT enforcement-actions file (11,440 rows: warning notices, CAP requests, etc.) — [hospital-ledger enforcement seed](https://github.com/barkleesanders/hospital-ledger/blob/main/seed/cms_enforcement.csv)
  - siddhantjena13/mrf-watch — [GitHub](https://github.com/siddhantjena13/mrf-watch)
  - ChelseaKR/mrf-honest — [GitHub](https://github.com/ChelseaKR/mrf-honest)
  - CMS's own validator CLI and library (`CMSgov/hpt-validator-cli`, `CMSgov/hpt-validator`) — [CMS repo](https://github.com/CMSgov/hospital-price-transparency)
- **Trilliant Health "oria-data" is a commercial index.** It publishes per-hospital `cms-hpt.txt`, file format, schema version and size pages (seen in search results only) — [Trilliant oria-data](https://oria-data.trillianthealth.com/hospital/intermountain_health_intermountain_medical_center-20c3b)
- **CMS provides tools, not a URL directory.** Its official repo offers a TXT File Generator and a File Naming Wizard, not a list of hospital MRF URLs — [CMS repo README](https://github.com/CMSgov/hospital-price-transparency)

### Inferences
- **Best roster recipe:** use POS (CCN, beds, type, active status), join HGI for clean names, add NPPES/CCN–NPI crosswalks (Moqri ships `ccn_npi.csv`), then seed domains from Moqri's `system_domains.csv` plus Wikidata/OSM.
- **Don't rebuild the starting crawl.** Moqri's `catalog.csv` and the Tracker's `manifest.csv` are reasonable starting points that can be revalidated weekly instead of crawled from scratch. Use them only as leads, because each contains mis-attributions (see Q2).

### Gaps
- **AHA Annual Survey (licensed) and NPPES website fields were not examined.** NPPES generally does not carry websites, but that was not verified here.
- **Turquoise's and PatientRightsAdvocate's databases could not be checked** for public availability or licensing, because search was exhausted.
- **Whether CMS itself publishes any MRF URL list** (for example, from enforcement) could not be confirmed beyond the absence of one in its GitHub repo.

---

## Q5. MRF sizes in practice and update frequency

### Takeaway
- **Size.** HEAD Content-Length for 3,615 files (Dec 2026) gives a median of **32 MB**, a p90 of 450 MB, a p99 of 3.3 GB and a maximum of **36.8 GB**. 156 files exceed 1 GB.
  - Full downloads of 2,285 files (Oct 2026) give a median of 51 MB and total about 0.5 TB.
  - The largest are academic and system CSVs: University of Kansas (36.8 GB), University of Utah (33.7–43.6 GB), Mayo Rochester (13.4 GB), UKHS Olathe (10.1 GB) and Catholic Health Buffalo (8.4–8.5 GB).
- **Update frequency.** Nearly all files carry an in-file date within the last 12 months (98%), but only 36% within 6 months and 15% within 90 days.
  - Dates cluster around **Jan 1 and Apr 1, 2026** (the v3.0 effective and enforcement dates) and Sept 2026.
  - Large systems show **annual** (Advocate, UCHealth) or **semiannual** (HCA, Mar 1 and Sep 1) refresh cycles.

### Cited Findings
- **Size distribution, HEAD** (n = 3,615 unique MRF URLs with Content-Length, Moqri 2026-12-07) — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv):
  - Percentiles: p10 0.25 MB, p25 6.6 MB, median 32.4 MB, p75 154 MB, p90 450 MB, p95 847 MB, p99 3,274 MB, max 36,814 MB.
  - Counts above thresholds: over 100 MB 1,143; over 500 MB 317; over 1 GB 156; over 5 GB 9; over 10 GB 3.
- **Size by format** (Moqri HEAD) — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv):

  | Format | n | Median | p90 | Max |
  |---|---|---|---|---|
  | CSV | 2,564 | 32.8 MB | 498 MB | 36.8 GB |
  | JSON | 634 | 69.0 MB | 495 MB | 5.0 GB |
  | ZIP | 402 | 16.8 MB | 119 MB | 412 MB |
  | XLSX | 14 | 0.2 MB | — | — |

  HCA's JSON files: median 409 MB, max 2,244 MB (n = 160).
- **Format mix across 4,975 unique MRF URLs (Moqri):** CSV 3,071, JSON 1,036, ZIP 480, unknown 346, HTML 27, XLSX 14, XLS 1. The Tracker's file kinds (Sept 2026, 3,986 rows): CSV 2,521, JSON 800, ZIP 450 — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv); [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv)
- **Size distribution, full downloads** (2,285 unique files archived Oct 2026): p10 1.7 MB, p25 12.1 MB, median 51.1 MB, p75 199 MB, p90 499 MB, p99 2,170 MB, max 36,780 MB; total about 0.5 TB — [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv)
- **Largest files observed (Dec 2026 HEAD unless noted)** — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv); [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv):

  | File | Size |
  |---|---|
  | University of Kansas Health System KC campus, CSV | 36,814 MB |
  | University of Utah Hospital, CSV | 33,724 MB (43,594 MB in Sept) |
  | Mayo Clinic Rochester, CSV (Tracker) | 13,351 MB |
  | UKHS Olathe | 10,095 MB |
  | Mercy Hospital of Buffalo | 8,468 MB |
  | Sisters of Charity Hospital | 8,359 MB |
  | Community Hospital East | 7,797 MB |
  | UT Health San Antonio (Azure Front Door) | 5,533 MB |
  | Broward Health Medical Center (HPI) | 5,231 MB |
  | Northwestern Memorial, JSON | 5,020 MB |
  | Atrium Carolinas Medical Center (HPI) | 4,137 MB |

- **Schema versions declared in files** (Tracker, Sept 2026, 3,986 rows) — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv):
  - v3 variants: "3.0.0" 3,331; "3.0" 62; "3.0.1" 39; "3.00" 6; "3.0.2" 2; "3" 2; "3.0,0" 1.
  - Older: "2.0.0" 140; "2.2.0" 53; "2.1.0" 2; "2" 3; "1" or "1.0.0" 10.
  - Invalid: "4.0.0" 36.
  - Blank or unparsed: 293.
- **v3.0 timing.** CMS's v3.0 data dictionary implements the CY2026 OPPS/ASC final rule requirements, "effective January 1, 2026, with CMS enforcement beginning April 1, 2026" — [CMS CSV data dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **In-file `last_updated_on` recency** (n = 3,839 parseable, relative to 2026-12-07) — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv):
  - Within 90 days: 15%. Within 180 days: 36%. Within 365 days: 98%. Older than 365 days: 83 files. Future-dated: 4.
  - Monthly counts: Dec 2025 142, Jan 2026 396, Feb 138, Mar 489, Apr 974, May 172, Jun 171, Jul 200, Aug 218, Sep 505, Oct 164, Nov 171.
- **HTTP Last-Modified recency** (n = 3,959): 36% within 90 days, 60% within 180 days, 98% within 365 days — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **Tracker staleness (Sept 2026):** median 159 days since the declared update, p90 250 days; 156 files stale by more than 365 days — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv)
- **Date formatting is inconsistent.** Of in-file dates, 2,359 are `YYYY-MM-DD` and 1,479 are `M/D/YYYY`, with a few others such as `06-30-26` and free text — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **Observed refresh cadences** (Sept/Oct in-file date → Dec in-file date) — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv); [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv):

  | Hospital | Sept/Oct date | Dec date | Pattern |
  |---|---|---|---|
  | HCA (Medical City Dallas, HCA Florida Kendall) | 2026-03-01 | 2026-09-01 | Semiannual |
  | CommonSpirit Phoenix | 2026-02-28 | 2026-09-30 | — |
  | Advocate Christ | 2025-11-04 | 2026-11-03 | Annual |
  | UCHealth University of Colorado Hospital | 2025-11-01 | 2026-11-23 | Annual |
  | Atrium Carolinas Medical Center | 2025-12-04 | 2026-10-29 | — |
  | UPMC Presbyterian | 2026-03-06 | 2026-10-08 | — |
  | BSW Temple | 2026-06-13 | 2026-10-30 | — |
  | Hurley | 2026-03-23 | 2026-11-24 | — |
  | University of Utah | 2025-07-01 | 2026-08-26 | — |
  | MSK | — | 2026-12-01 (Last-Modified 2026-12-02) | — |

- **Files grow between versions.** Atrium Carolinas Medical Center went from 2.88 GB to 4.14 GB; Mercy Hospital of Buffalo went from 5.03 GB (v2.0.0, 2025) to 8.47 GB (v3, 2026) — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv); [FH bot hospitals.csv](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/blob/main/data/hospitals.csv)

### Inferences
- **Weekly polling is enough for most hospitals.** Few hospitals refresh more often than quarterly; the mode is once or twice a year, with bursts in Jan, Apr and Sep. Use conditional requests (`If-None-Match`/`If-Modified-Since`) where Last-Modified exists, and watch for URL changes in `cms-hpt.txt`, because WordPress and dated filenames create new URLs.
- **Storage budget.** A full national snapshot is on the order of 0.5–1+ TB uncompressed. 2,285 files already total about 0.5 TB, and the roughly 4,975 MRF URLs include many multi-GB CSVs. Keeping history multiplies this.
- **Version strings need normalizing.** Treat "3.0", "3.00", "3", "3.0,0" and "3.0.x" as v3. Treat "4.0.0" as invalid. Keep v2.x parsers for laggards (about 5% of files in Sept 2026).

### Gaps
- **Per-file row counts and compression ratios are unknown** beyond IMC (about 154k charges and 3.7M charge details per an older Trilliant snippet).
- **No national wide-vs-tall split was available.**

---

## Q6. Bot protection, robots.txt, signed or expiring URLs, JavaScript and email gates

### Takeaway
The main barriers are:
- **Bot challenges and blocks on the `cms-hpt.txt` pointer.** About 11% of hospitals refused an identified research crawler: HTTP 403 from Cloudflare or Akamai, or HTTP 202 AWS-WAF-style challenges.
- **TLS chain errors**, notably on PARA's host for Python clients.
- **Servers that refuse HEAD or omit Content-Length.**
- **Vendor endpoints that are JavaScript- or token-driven.**
- **Occasional `robots.txt` disallows**, notably on Widen's DAM, which hosts CommonSpirit Colorado's files.

Expiring presigned URLs are essentially absent: HCA's Azure SAS URLs use a stored access policy with no visible expiry. I found no email-gated MRFs.

### Cited Findings
- **Refusal counts for the pointer** (Moqri, identified User-Agent) — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv); [Moqri domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv); [Moqri discover.py](https://github.com/Moqri-Lab/hospitals/blob/main/hpthub/discover.py)
  - **By hospital:** 676 of 6,166 CCNs have `match_status = blocked`. Catalog rows show 565 "refused automated access (HTTP 403)", 107 "HTTP 202" (the code comments that "AWS WAF and similar bot checks answer a challenge with 202"), 7 "HTTP 429", 65 TLS certificate errors and 55 "returned a web page instead of a text file".
  - **By domain (3,853 checked):** 253 returned 403, 129 returned 202, 4 returned 429, 135 had TLS errors, 217 returned HTML, 370 returned 404, and 77 did not resolve.
- **Named domains returning 403 to the identified crawler** include adventhealth.com, adventisthealth.org, avera.org, bannerhealth.com, baptisthealthsystem.com, beaumont.org, benefis.org, billingsclinic.com, bronsonhealth.com, browardhealth.org, bryanhealth.com, capecodhealth.org, centracare.com, hopkinsmedicine.org and mayoclinic.org — [Moqri domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv); [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **Rate limiting (HTTP 429)** came from orlandohealth.com, uconnhealth.org and bayfronthealth.com — [Moqri domains.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/domains.csv)
- **Cloudflare challenges on the pointer while the MRF stays open.** UHS behavioral hospitals (thebridgeway.com, rivendellofarkansas.com, springwoodsbehavioral.com) block `/cms-hpt.txt` behind a Cloudflare browser challenge ("HTTP 403 response with Cf-Mitigated: challenge"). The MRF CSVs on `uhsfilecdn.eskycity.net` are still directly downloadable — [Tracker outreach log](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/cms_data/outreach.public.json)
- **Cloudflare challenges on the MRF itself.** Stamford Health's MRF link "returns a Cloudflare JavaScript challenge" — [Tracker browser reviews](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-browser-reviews.json)
- **WAF mentions across the Tracker's 5,419-hospital verification file:** Cloudflare 95 hospitals, Akamai 17, SiteGround captcha 13, other captcha 12, Imperva/Incapsula 0 — [Tracker nationwide-verification.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-verification.csv)
- **Akamai "Access Denied" pages even in a real browser.** Seen at Texas Health Huguley, Tidelands Health, the MyMichigan shared root pointer, and a Gladwin-specific CSV. One file "returned an Akamai HTML 403 before any CSV bytes" — [Tracker browser reviews](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-browser-reviews.json)
- **Egress network matters** (Hospital Ledger's Cloudflare Worker fetcher) — [hospital-ledger edge-fetch.md](https://github.com/barkleesanders/hospital-ledger/blob/main/ops/edge-fetch.md):
  - SiteGround `sgcaptcha` challenges Cloudflare IPs (continuecare.org).
  - Akamai answers a 404 "Access Denied" to the edge (benefis.org).
  - WP Engine answers "Site is not available".
  - Some origins drop Cloudflare IPs (522).
  - Fetching from a Paris point of presence made small US hospitals drop connections (mostly 522), so the Worker was pinned to US-East.
- **robots.txt disallows.** CommonSpirit Colorado (`centura.org`, 20 locations) is "`robots.txt`-disallowed at `csdam.widen.net`". mrf-honest obeys robots.txt, so it got 20 requests and no files — [mrf-honest finding 2026-09-13](https://github.com/ChelseaKR/mrf-honest/blob/master/docs/findings/what-one-origin-cost-2026-09-13.md). mrf-honest treats an unreadable robots.txt as a complete disallow per RFC 9309 §2.3.1.4, and two hospitals were lost that way in its sample — [mrf-honest SAMPLING-FRAME](https://github.com/ChelseaKR/mrf-honest/blob/master/docs/SAMPLING-FRAME.md). myrgh.org returned 403 even for robots.txt — [Tracker data](https://github.com/anthonyisnotadev/cms-hpt-tracker/tree/main/data/hpt-audit)
- **Identified clients get refused outright.** One of mrf-honest's 17 JSON-cohort files "answered HTTP 403 to one identified request" — [mrf-honest README](https://github.com/ChelseaKR/mrf-honest/blob/master/README.md)
- **Signed URLs.** Of 8,505 `cms-hpt.txt` entries, 444 carry an Azure SAS token, all HCA (`?si=dpx-pt-json-access-policy&spr=https&sv=2026-02-06&sr=c&sig=…`). None carry an explicit `se=` expiry, and **no S3 presigned (`X-Amz-Signature`) or CloudFront-signed URLs were found**. 1,552 entries have a query string and 1,191 point at dynamic endpoints (`.aspx`, `.ashx`, `.php`, `/api/`) — [Moqri hpt_txt_entries.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hpt_txt_entries.csv)
- **HEAD refusals and missing lengths.**
  - 437 of 4,975 MRF URLs refused HEAD and needed `GET` with `Range: bytes=0-0`; the code notes "Box, API gateways, some CDNs" do this — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv); [Moqri discover.py](https://github.com/Moqri-Lab/hospitals/blob/main/hpthub/discover.py)
  - All Craneware API URLs fall in this group, as do Ascension, Sutter and Box links — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
  - 909 of 4,524 reachable MRFs sent no Content-Length: 428 CSV, 378 JSON, 75 ZIP — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **TLS chain problems.**
  - All 314 PARA `apps.para-hcfs.com` MRF URLs failed with `SSLError` in Moqri's Python client — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
  - The Tracker did retrieve PARA files, with CMS 3.0.0 headers — [Tracker manifest.csv](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/manifest.csv)
  - Moqri's client includes a workaround that fetches a missing intermediate certificate via the certificate's Authority Information Access field ("adds the intermediate certificate a server forgot to send") — [Moqri http.py](https://github.com/Moqri-Lab/hospitals/blob/main/hpthub/http.py)
- **JavaScript-driven downloads.**
  - PARA tool pages map controls to `dbName` in page JavaScript; one Neshoba County General check found "the clicked report is a JavaScript download and no CMS CSV/JSON/XLSX bytes… were retrieved" — [Tracker browser reviews](https://github.com/anthonyisnotadev/cms-hpt-tracker/blob/main/data/hpt-audit/nationwide-browser-reviews.json)
  - Arkansas Surgical Hospital's file was only obtainable by clicking a download button on a Clariti `QuotableService.csp` page — [FH bot data](https://github.com/betsyflickinger-max/files.healthcare_price-files-bot/tree/main/data)
- **Mislabeled Content-Types.** Among reachable CSVs, 885 were served as `application/octet-stream`, 34 as `application/vnd.ms-excel` (Mayo, BSW), 14 as `text/comma-separated-values`, 11 as `text/plain` and 6 as `text/html`. Among JSONs, 415 were `application/octet-stream`, 62 `application/force-download` (Hyve) and 17 `application/x-unknown` — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **HTML instead of data.** 16 HospitalPriceDisclosure.com `Download.aspx?pxi=` URLs (e.g., Augusta Health, Reunion Rehabilitation Denver, Coralvita Richardson) returned `text/html` rather than data — [Moqri hospital_mrfs.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/discovery/hospital_mrfs.csv)
- **Pointer moved or vanished.** bswhealth.com/cms-hpt.txt returned 404 in Dec 2026, although an Internet Archive copy from 2026-09-23 still lists the files — [Moqri catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)

### Inferences
- **Collector checklist:**
  - Identify yourself, but also be able to retry from a residential-like US egress. Fall back to the Internet Archive or Common Crawl for blocked `cms-hpt.txt` files, as Moqri does.
  - Cache last-known-good MRF URLs, because the MRF host is usually not protected even when the pointer is.
  - Support AIA intermediate-certificate fetching (TLS chain repair).
  - Use Range-GET when HEAD is refused.
  - Sniff content by magic bytes and treat HTML responses as failures.
  - Preserve literal `*` and `%20` in tokenized URLs.
  - Honor `Retry-After`.
  - Decide a robots.txt policy up front. The Widen case means a strict robots-obeying collector will miss some CommonSpirit files that CMS says must be machine-accessible.
- **HCA's SAS URLs can be revoked centrally.** Because they use a stored access policy, HCA can invalidate them by changing the policy. Re-read HCA's `cms-hpt.txt` before each download rather than storing the signed URL long term.
- **Hard cases need a headless browser.** For PARA and Clariti-style JavaScript downloads, prefer the direct `Reports.aspx?...fileType=CSV` URL that the hospital's `cms-hpt.txt` lists, and keep a headless browser only for the remainder.

### Gaps
- **The specific WAF vendor behind most 403/202 responses was not recorded** by the crawlers. Only the Cloudflare and Akamai cases above are confirmed. AWS WAF is inferred from the HTTP 202 behavior, not confirmed from headers.
- **No public examples of email-gated or login-gated MRFs** were found in these datasets. The only login-page reference was a 2022-era TPAFS entry (Abington/Jefferson `login.aspx` page), and its current status is unverified — [hospital-ledger TPAFS seed](https://github.com/barkleesanders/hospital-ledger/blob/main/seed/tpafs_hospital_mrf_links.csv)
- **robots.txt rules per hospital were not tabulated** across the national set. Only individual cases (Widen, myrgh.org) are documented.
