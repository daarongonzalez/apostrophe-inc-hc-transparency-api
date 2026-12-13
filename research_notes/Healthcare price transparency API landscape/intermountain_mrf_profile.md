# Hands-on profile of a real v3.0 hospital MRF: Intermountain Medical Center (Murray, UT)

Source key, used in the citations below:
- **[MRF]** is the uploaded file `942854057_intermountain-medical-center_standardcharges.csv`: 389,627,161 bytes, SHA-256 `3273e79d9f9a0a1e43fecc5a3486688a18a1618facbe4f87c15cac9c9c75ea1c`, profiled on 2026-12-13. Note that the brief described a ~207 MB file at a `.stage-tmp…` path. That path no longer existed; the only file in the upload folder was this 389.6 MB CSV. Every number below comes from my own scripts run over it. The scripts are in `/tmp/claude-0/s/389637566689/scratchpad/mrf_profile/scripts/` (01_structure.py … 10_numeric_validity.py), and their raw outputs are in `…/mrf_profile/out/`.
- **[CMS-CSV]** is the CMS Hospital Price Transparency CSV Data Dictionary v3.0, from the CMSgov/hospital-price-transparency repo on the master branch, at commit 6855f04 (2026-11-24).
- **[CMS-WIDE]** is the CMS v3.0.0 wide CSV template. **[CMS-TIMELINE]** is the CMS implementation timeline. **[CMS-UPDATE]** is the CMS v2.2 to v3.0 update guide.

[MRF]: file:///mnt/user-data/uploads/3dffc434-18b7-454a-ad43-2c39add35edb/942854057_intermountain-medical-center_standardcharges.csv
[CMS-CSV]: https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md
[CMS-WIDE]: https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/templates/V3.0.0_Wide_CSV_Format_Template.csv
[CMS-TIMELINE]: https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/IMPLEMENTATION_TIMELINE.md
[CMS-UPDATE]: https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/UPDATE_GUIDE.md
[SCRIPTS]: file:///tmp/claude-0/s/389637566689/scratchpad/mrf_profile/scripts/

## Size and shape: rows, columns, encoding, line endings, malformed rows

### Takeaway
The file is a clean, RFC-4180-parseable wide CSV with 86,885 data rows and 847 columns. 828 of those columns (97.8%) are payer/plan columns: 92 payer-plan combinations × 9 fields each. There are no malformed rows. The difficulty is not parsing. It is that roughly 28% of item×plan cells are populated, and 65% of the bytes are repeated free-text notes.

### Cited Findings
- **Size and lines.** The file is 389,627,161 bytes with 86,888 physical lines: 2 metadata lines, 1 header line, and 86,885 data rows. Every line ends in CRLF. There is no UTF-8 BOM. — [MRF][MRF]
- **Encoding.** The file is UTF-8, but only 10 cells hold non-ASCII text: an en dash (U+2013) in descriptions such as `NUTRITIONAL FEEDING – ADULT (LUTHERAN)`. Because these sit deep in the file, `file(1)` reports "CSV ASCII text". An ingester that sniffs only the first bytes would guess the wrong encoding. — [MRF][MRF]
- **Column counts.** All 86,888 records have exactly 847 fields, including rows 1–2, which are padded with 838 empty columns. No cell contains an embedded newline. The longest cell is 243 characters. All 847 header names in row 3 are unique. — [MRF][MRF] (01_structure.py)
- **Column layout.** There are 19 item-level columns: `description`, `code|1..4` with their `|type` columns, `billing_class`, `setting`, `drug_unit_of_measurement`, `drug_type_of_measurement`, `modifiers`, `standard_charge|gross`, `standard_charge|discounted_cash`, `standard_charge|min`, `standard_charge|max` and `additional_generic_notes`. They are followed by 92 blocks of 9 payer columns, in alphabetical payer order from `AG Administrators|USU Athletics` to `iFIT|Commercial`. — [MRF][MRF]
- **Fill rate.** Of the 7,993,420 possible item×plan cells (86,885 × 92), 2,257,168 (28.2%) have any payer data. — [MRF][MRF] (02_to_tall.py)
- **Whitespace.** 10 cells have leading or trailing whitespace. Examples are NDC codes `'09999024501 '` and `'08888053901 '`, and descriptions with trailing spaces. The hospital address in row 2 also ends in a space. — [MRF][MRF]
- **Where the bytes go:**
  - Payer notes: 250.7 MB (64.7%).
  - Methodology strings: 54.9 MB (14.2%).
  - Negotiated dollars: 21.4 MB (5.5%).
  - Percentages: 11.0 MB (2.8%).
  - Count: 9.1 MB (2.3%).
  - All 19 item columns together: 8.3 MB (2.1%).
  - The algorithm, median, 10th and 90th percentile columns are about 8.0 MB each, which is almost nothing but delimiters. — [MRF][MRF] (08_bytes_misc.py)
- **One note dominates.** The single most repeated note takes 157.2 MB, or 40% of the file: "Rate only applies when calculated under All Other contract terms | No historical remittance data available for this CDM code type under the specified payer/plan, as remittances do not itemize at the CDM level." A second boilerplate note takes another 48.2 MB. — [MRF][MRF]
- **Compression.** Plain `gzip` shrinks the file from 389.6 MB to 9.76 MB, about 40×. — [MRF][MRF]

### Inferences
- **Repetition, not volume.** The file's size comes from repeated text in a sparse grid, not from data volume. Dictionary-encoded columnar storage, or a notes lookup table, removes almost all of it. An ingestion pipeline should store notes as interned IDs.
- **Read with an explicit dialect.** CRLF line endings, the absence of a BOM, and late non-ASCII characters mean the reader should declare UTF-8 and RFC 4180 quoting explicitly rather than sniff the file.

### Gaps
- I could not compare against Intermountain's earlier MRFs or other hospitals' files, so I can't say whether this cleanliness is typical. Only this one file was available.

## Schema conformance against the CMS v3.0.0 wide CSV template

### Takeaway
The file declares v3.0.0 and has every required v3.0 header, including the new `type_2_npi`, `attester_name`, the attestation header, and per-plan `median_amount`, `10th_percentile`, `90th_percentile` and `count`. All enumerations are valid values, and every numeric cell is well formed. Formal conformance is high. Semantic conformance is weaker:
- HCPCS codes are labeled CPT.
- The new allowed-amount fields are effectively empty: only 60 of 1.1M qualifying cells hold a value, because "count = 0" is used everywhere.
- 220 cells miss required methodology and count values.
- The de-identified min/max hold percentages on 610 rows.

### Cited Findings
- **The v3.0 template.** Row 1 has `hospital_name, last_updated_on, version, location_name, hospital_address, license_number|[state], type_2_npi, [attestation statement as header], attester_name`. Row 3 has `description, code|[i], code|[i]|type, modifiers, setting, drug_unit_of_measurement, drug_type_of_measurement, standard_charge|gross, standard_charge|discounted_cash`, then nine payer-specific headers per plan, then `standard_charge|min, standard_charge|max, additional_generic_notes`. The nine payer headers are `negotiated_dollar`, `negotiated_percentage`, `negotiated_algorithm`, `median_amount`, `10th_percentile`, `90th_percentile`, `count`, `methodology` and `additional_payer_notes`. — [CMS-WIDE][CMS-WIDE]
- **New and removed elements.** New elements effective 2026-01-01, with enforcement from 2026-04-01: the attestation statement, attester name, Type 2 NPI(s), and the median, 10th percentile and 90th percentile allowed amounts plus their count. "Estimated Allowed Amount" and the old affirmation statement were removed. — [CMS-TIMELINE][CMS-TIMELINE]; [CMS-UPDATE][CMS-UPDATE]
- **The file's row 1 and row 2 metadata:**
  - `hospital_name` = "IHC Health Services Inc., DBA Intermountain Health Intermountain Medical Center"
  - `last_updated_on` = `8/5/2026`
  - `version` = `3.0.0`
  - `location_name` = "Intermountain Health Intermountain Medical Center"
  - `hospital_address` = "5121 Cottonwood St, Murray, UT 84107 " (with a trailing space)
  - `type_2_npi` = `1043220650`
  - `license_number|UT` = `2023-HOSP-F23-106909`
  - `attester_name` = "Troy Spring"
  - attestation = `TRUE`

  All nine required elements are present. They are in a different order from the template (`type_2_npi` comes before the license, and `attester_name` before the attestation). — [MRF][MRF]
- **The NPI is well formed.** `1043220650` passes the NPI Luhn check (prefix 80840, check digit 0). I did not verify that it is active or that its taxonomy starts with 28 or 27. — [MRF][MRF] (08_bytes_misc.py)
- **Accepted formats.** CMS accepts `M/D/YYYY` for `last_updated_on`, although ISO 8601 is the required format. Valid attestation values are `true` and `false`, case-insensitive, and `true` is needed to satisfy the regulation. — [CMS-CSV][CMS-CSV]
- **Row 3 headers.** All required v3.0 row-3 headers are present for all 92 plans, and every plan has all 9 payer fields. There are no `estimated_amount` columns, so the v2.2 element was correctly removed. The file adds the optional `billing_class` column. It omits the optional `financial_aid_policy` and `general_contract_provisions`. — [MRF][MRF]; optional elements per [CMS-CSV][CMS-CSV]
- **Valid code types** per CMS: CPT, NDC, HCPCS, RC, ICD, DRG, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, LOCAL, EAPG, HIPPS, CDT, CDM, TRIS-DRG, CMG and MS-LTC-DRG. — [CMS-CSV][CMS-CSV]
- **Code types used in the file:** CPT, CDM, MS-DRG, RC, NDC, LOCAL and APR-DRG. All are valid enum values, and HCPCS is never used. Every code has a type and every type has a code. — [MRF][MRF]
- **Other enumerations are all valid:**
  - methodology: only `case rate`, `fee schedule`, `percent of total billed charges` and `per diem`; `other` is never used
  - setting: `inpatient`, `outpatient` and `both`
  - drug type: ML, EA, GM, UN and ME
  - billing_class: `facility` and `professional`
  - — [MRF][MRF]
- **Count values** are all valid: 1,102,642 are `0`, 35 are `1 through 10`, and 25 are integers of 11 or more with no thousands separator. CMS defines exactly those three forms. — [MRF][MRF]; [CMS-CSV][CMS-CSV]
- **Numeric cells are clean.** All 3,566,302 non-empty numeric cells (gross, cash, min, max, dollar, percentage, drug unit, median, p10 and p90) are plain positive numbers with at most 2 decimals. None contain `$`, thousands separators, zeros or negatives. CMS treats zero or negative values in numeric fields as deficiencies. — [MRF][MRF] (10_numeric_validity.py); [CMS-CSV][CMS-CSV]
- **Conditional requirements (CMS rules 1–12) against the file:**
  - **R1** (a charge needs a methodology) fails on 220 cells.
  - **R7** (a percentage or algorithm needs a count) fails on 220 cells.
  - **R8** (a percentage or algorithm needs percentiles unless count = 0) fails on 220 cells.
  - **R3** (code/type pairing): 0 failures.
  - **R4** (`other` needs a note): 0 failures.
  - **R9** (count = 0 needs a note): 0 failures.
  - **R10** (an NDC needs drug unit and type): 0 failures.
  - **R12** (drug unit and type must come together): 0 failures.
  - The 220 failing cells all sit on 12 code-less "modifier" rows. Examples: "Bilateral Procedure", modifier `50`, 150%; "Assistant Surgeon", modifier `80`, 16%. They carry a percentage plus the note "Payment adjustment for the item or service to which the modifier is appended", but no methodology and no count. — [MRF][MRF]; rules from [CMS-CSV][CMS-CSV]
- **Allowed amounts are almost empty.** Of 1,102,922 cells with a negotiated percentage, 1,102,642 report `count` = `0`, each with an explanatory note, so they legally skip the median and percentiles. Only 60 cells in the whole file have median, p10 and p90 values. All 60 are revenue-code 0450 "Emergency Room – General Classification" rows for small plans such as Regence Valuecare (count 7,645), Aetna Standard (4,386) and Cigna HMO (263). — [MRF][MRF]
- **A min/max unit problem.** CMS defines the de-identified min/max as coming from the set of negotiated dollar amounts. In this file, on all 610 rows that have no payer dollar amount, `standard_charge|min` and `standard_charge|max` equal the min and max of the negotiated *percentages*. Examples: CPT 33882 shows min 42.4 and max 50.6, and modifier `50` shows 150. — [MRF][MRF]; [CMS-CSV][CMS-CSV]
- **Stale v2.2 wording.** 60 payer notes still say "Estimated allowed amount based on one or more instances…", a v2.2 term that v3.0 removed. — [MRF][MRF]; [CMS-UPDATE][CMS-UPDATE]

### Inferences
- **A validator can't catch the real problems.** A schema-only validator, such as the CMS online validator, would likely pass almost all of this file. The meaningful issues are semantic: wrong code-system labels, percentages in dollar fields, and no allowed amounts. An ingestion pipeline needs its own semantic checks.
- **The v3.0 allowed-amount fields deliver little here.** The hospital's stated reason is that "remittances do not itemize at the CDM level". It uses `count=0` plus a note for every percent-of-charges cell. That is form-compliant, but it gives consumers almost no allowed-amount data. Other v3.0 files may behave the same way, so APIs should not assume median and percentile values exist.

### Gaps
- I did not run the official CMS validator, which is a separate tool. The rule checks above are my own SQL implementations of the 12 conditional requirements.
- I could not verify the NPI's taxonomy or active status. NPPES is not reachable from this environment.

## Payers and plans: names, counts, messiness, canonicalization

### Takeaway
The headers contain 45 payer strings and 92 payer-plan combinations. Plan names mix product lines (Medicare Advantage HMO/PPO, ACA individual, Medicaid, CHIP, FEHBP), employer groups (USU Athletics, BYU Athletics, iFIT, Tanner LLC), workers' comp carriers, and the generic placeholder "Commercial", which is used 20 times. Coverage is very uneven:
- 17 plans have only 10–11 rows (ER revenue codes only).
- 26 plans have rate sets identical to another plan's.
- There are only 66 distinct rate sets across the 92 plans.

### Cited Findings
- **All 45 payers and their plans** (plans in brackets) — [MRF][MRF]:
  - AG Administrators [USU Athletics]
  - AWH Connected [Connected Utah]
  - Aetna [Connected, Extended, Medicare Adv HMO, Medicare Adv PPO, Standard]
  - American Health [Medicare Adv UT HMO I-SNP]
  - BYU Athletics [Commercial]
  - BYU Risk Management [Workers Comp]
  - Campbell Scientific [Commercial]
  - Cigna [HMO, PPO/EPO, Utah Connect/Local Plus]
  - CorVel Corporation [Workers Comp]
  - Corporation of the President [Workers Comp]
  - Deseret Mutual [All Other, Select]
  - Donor Connect [Other]
  - EMI Health [Mint, Network Care]
  - EMI [Commercial]
  - First Choice [Commercial]
  - Franklin County [Commercial]
  - Global Excel [Commercial]
  - Health Partners of Nevada [Medicare Advantage]
  - Health Plan of Nevada [Medicaid]
  - Health Utah [Commercial]
  - Healthy U [Medicaid]
  - Humana [Commercial, Medicare Choice PPO]
  - Hygeia Corporation [Commercial]
  - Injury Care of Nevada [Workers Comp]
  - Intermountain Caregiver Plan [Med Network, Share Network]
  - Juniper Systems [Commercial]
  - LW Miller [Commercial]
  - Managed Care Admin [Commercial]
  - Management and Training Corp [Workers Comp]
  - MedCare International [Commercial]
  - Molina [CHIP, Marketplace, Medicaid, Medicare Advantage, Medicare Choice Care HMO, Medicare Complete Care HMO SNP]
  - MotivHealth [Commercial]
  - PEHP [Advantage Non-State, Advantage State, Preferred Care, Summit, Summit Exclusive]
  - Prodegi Corp Benefit [Commercial]
  - Regence BCBS [BlueOption, Bridgespan RealValue, Cardiac Care, FEHBP, Focal Point, High Performance, Individual Family, MedAdvantage PPO, SaveWell, Traditional, Valuecare, Valuecare Cardiac]
  - SelectHealth [CHP, Commercial, FEHBP, Med Individual ACA, Medicaid, Medicare Advantage, SelectCare, SelectShare, SelectValue, Signature Individual ACA, Value Individual ACA]
  - SpringTide [Commercial]
  - Tanner LLC [Commercial]
  - TriWest [Veterans Choice]
  - UHC [Charter UT, Medicare Advantage, Non-Options PPO, Options PPO]
  - UT Cancer Control [Other]
  - UofU [CHIP-Healthy U, Health Plus Marketplace, Healthy Preferred, Healthy Premier, Premier Marketplace]
  - WCF Insurance [Workers Comp]
  - Wise Network [Commercial]
  - iFIT [Commercial]
- **Plan counts per payer:** SelectHealth 11, Regence BCBS 12, Molina 6, Aetna 5, PEHP 5, UofU 5, UHC 4, Cigna 3. 33 payers have exactly one plan. Plan name "Commercial" appears 20 times, "Workers Comp" 6 times and "Other" twice. — [MRF][MRF]
- **Messy names.** The same organization appears under different strings: `EMI` versus `EMI Health`, and `UofU` versus `Healthy U` versus the plan `UofU|CHIP-Healthy U`. Payer names are abbreviated (`UHC`, `Regence BCBS`, `PEHP`). Plan names contain `/` and `-` (`PPO/EPO`, `Utah Connect/Local Plus`, `CHIP-Healthy U`). No payer or plan name contains `|`, so splitting headers on `|` gave exactly 4 parts for `standard_charge|…` headers and 3 parts for the allowed-amount headers. — [MRF][MRF]
- **Uneven coverage.** The biggest plans have about 67,000 non-empty item rows (SelectHealth Med/Value/Signature Individual ACA). The 18 MA, Medicaid and SelectHealth ACA plans each have 30,892–30,948 professional-fee rows, while every other plan has 56 or fewer professional rows. 17 plans have only 10–11 rows: Aetna Standard, Cigna HMO, Cigna Utah Connect/Local Plus, Humana Commercial, Molina Marketplace, PEHP Summit, PEHP Summit Exclusive, Health Utah, four UofU plans, and Regence Bridgespan RealValue, SaveWell, Valuecare, Individual Family and Focal Point. For these plans the only entries are ER revenue codes 0450–0459 at a percentage of billed charges, with no dollar amounts. UT Cancer Control has 80 rows. — [MRF][MRF]
- **Duplicate rate sets.** Hashing each plan's full set of de-duplicated rate tuples gives 66 distinct rate sets for 92 plans. Examples of identical groups:
  - Aetna Extended = Cigna PPO/EPO = First Choice = Global Excel = MedCare International = Management and Training Corp (Workers Comp).
  - Campbell Scientific = iFIT = Franklin County = BYU Athletics = Juniper Systems = Tanner LLC.
  - Health Partners of Nevada MA = UHC MA = SelectHealth MA.
  - Health Plan of Nevada Medicaid = SelectHealth Medicaid.
  - Molina CHIP = UofU CHIP-Healthy U.
  - — [MRF][MRF]
- **Typical contract percentages.** Percent-of-charges contracts on chargemaster (CDM) rows are usually one percentage per plan:
  - 72% for 11 employer and TPA plans.
  - 85% for Aetna Extended, Cigna PPO/EPO, UHC Options PPO and others.
  - 42.4% for SelectHealth Commercial, CHP, FEHBP, SelectValue and SelectShare, and for Intermountain Caregiver Plan.
  - 26.4% for SelectHealth Value and Signature Individual ACA.
  - Donor Connect has 1.2% on inpatient rows and 23.4% on outpatient rows.
  - — [MRF][MRF]

### Inferences
- **A sketch of canonicalization.** Map each raw (payer, plan) string to:
  - a canonical payer organization (e.g. `UHC` → UnitedHealthcare; `EMI` and `EMI Health` → EMI Health; `UofU` and `Healthy U` → University of Utah Health Plans; `Regence BCBS` → Regence BlueCross BlueShield of Utah);
  - a product type taxonomy: commercial group, ACA individual/marketplace, Medicare Advantage (incl. SNP), Medicaid, CHIP, FEHBP, workers' comp, VA community care (TriWest), and other or special-purpose (Donor Connect is an organ procurement organization; UT Cancer Control is a state program);
  - an optional network or product name (e.g. "Connected", "Summit Exclusive").

  Employer-named "plans" (USU Athletics, BYU Athletics, iFIT, Juniper Systems, Tanner LLC, Campbell Scientific, Franklin County, LW Miller) behave like direct employer contracts or TPA-administered groups, and should be typed "employer group", not "plan". This mapping cannot be fully automated. It needs a curated crosswalk, maintained per hospital or per market.
- **Plan counts overstate coverage.** "92 plans" in the header overstates useful coverage. 17 plans carry only ER percentage-of-charges rows, so for a consumer on Aetna Standard or Cigna HMO the file has essentially no item-level price. An API should expose per-plan coverage stats rather than just list the plans.
- **Store rate sets once.** Because 26 plans duplicate another plan's rate set, storage can be normalized into a rate-schedule entity shared by several plans. The identical groups also suggest TPAs and rental networks are being priced off one shared contract.
- **Two payers look related.** SelectHealth and Intermountain Caregiver Plan share rate sets, and Intermountain is the hospital's own system. That suggests an affiliated insurer and an employee plan. This is background knowledge, not in the file.

### Gaps
- I could not confirm the corporate identity behind some strings (AWH Connected, Health Utah, First Choice, Hygeia, Prodegi, SpringTide, Wise Network, and whether "CHP" means CHIP) without external lookup. These need a payer reference such as the NAIC company codes or a commercial payer master.

## Items and services: code types, missing codes, settings, billing class, drugs, modifiers

### Takeaway
The file mixes three row families in one table:
1. Chargemaster (CDM) rows, 18,344 of them. They carry the only gross charges and cash prices, plus a CPT, revenue-code (RC) or NDC crosswalk.
2. CPT-level contract rows, 61,506 of them. They have no gross or cash price and carry fee schedule or case rate values.
3. MS-DRG rows, 6,944 of them, for inpatient case rates.

Code labeling is unreliable: 12,559 HCPCS Level II codes are labeled "CPT", MS-DRGs carry an "MS-" prefix, and revenue-code zero padding is inconsistent.

### Cited Findings
- **Code-type combinations per row** — [MRF][MRF]:
  - CPT only: 61,506 (70.8%)
  - CDM+CPT+RC: 9,974 (11.5%)
  - MS-DRG: 6,944 (8.0%)
  - CDM+NDC: 3,628 (4.2%)
  - CDM+CPT+NDC: 3,400 (3.9%)
  - CDM+RC: 1,310 (1.5%)
  - RC only: 60
  - CDM only: 32
  - LOCAL: 16
  - no code at all: 12
  - APR-DRG: 3
- **Standard codes.** 85,455 rows have at least one standard code (CPT/HCPCS, DRG or NDC). 1,418 rows have only CDM, LOCAL or RC codes, and 12 rows have no code at all (the modifier rows). — [MRF][MRF]
- **Distinct codes by labeled type:** CPT 15,782 (this includes HCPCS II), CDM 7,872, NDC 3,422, MS-DRG 844, RC 178, APR-DRG 3 and LOCAL 1. — [MRF][MRF]
- **HCPCS labeled as CPT.** 12,559 code cells covering 4,824 distinct HCPCS Level II codes (letter plus 4 digits, e.g. `J7042`, `A0425`, `G0380`, `J3391`) are typed `CPT`. The `HCPCS` type is never used. Non-CPT local codes `ATP02`–`ATP23` ("Automated Panel – N Tests") and `ZQ4196` are also typed `CPT`. — [MRF][MRF]
- **MS-DRG format.** All 6,944 MS-DRG codes are written `MS-001`…`MS-999` rather than `001`. For 753 of the 844 MS-DRGs, the same code appears with two descriptions that differ only in case, e.g. "HEART TRANSPLANT OR IMPLANT…" and "Heart Transplant Or Implant…". — [MRF][MRF]
- **Revenue code padding.** The 11,284 RC values on CDM rows are 3 digits (`611`, `450`). The 60 RC-only rows use 4 digits (`0450`, `0274`). — [MRF][MRF]
- **NDC formats.** 7,016 NDCs are 11 digits with no hyphens (`16714083001`). 6 are 10 digits (`8888043904`), 6 are hyphenated, one of them malformed (`09999-007202`), and some carry trailing spaces. Pseudo-NDC prefixes `08888` and `09999` appear on compounded or investigational drugs. — [MRF][MRF]
- **LOCAL rows.** The 16 LOCAL rows have code value `Other` and description "All Other". These are catch-all percent-of-charges rows. — [MRF][MRF]
- **APR-DRG rows.** The 3 APR-DRG rows use codes `8800`–`8802` with descriptions like "945/946 - REHAB - SPINAL/PARA". — [MRF][MRF]
- **Setting:**
  - outpatient 70,725 (81.4%), inpatient 16,148 (18.6%), both 12 (the modifier rows only).
  - CDM rows are duplicated per setting: 9,172 inpatient plus 9,172 outpatient.
  - All CPT rows are `outpatient`, including professional rows for inpatient-type procedures such as 27447 total knee arthroplasty and 59510 cesarean.
  - All MS-DRG rows are `inpatient`.
  - Of 15,066 CDM inpatient/outpatient twin pairs, 10,470 (69.5%) have the same gross and cash prices.
  - — [MRF][MRF]
- **Billing class.** facility 54,855; professional 32,018 (31,962 CPT and 56 CDM); null 12. — [MRF][MRF]
- **Drug fields** are populated on exactly the 7,028 NDC rows, and on no other rows:
  - ML: 3,512 rows, units 0.05–5,000
  - EA: 3,208 rows, always 1
  - GM: 268 rows
  - UN: 34 rows
  - ME: 6 rows
  - — [MRF][MRF]
- **Modifiers.** 23,522 rows (27.1%) carry modifiers, with 21 distinct strings:
  - `78`: 8,377
  - `80|81|82`: 5,342, plus the same set reordered as `81|82|80` (560) and `82|80|81` (508)
  - `50`: 4,355
  - `26`: 1,876
  - `TC`: 1,638
  - `62`: 519
  - `QW`: 226
  - `66`: 73
  - `62|66`: 30, versus `66|62`: 2
  - — [MRF][MRF]
- **Generic notes are unused.** `additional_generic_notes` is empty in every row. All context is in the payer-specific notes. — [MRF][MRF]
- **CDM descriptions differ from CPT descriptors.** For example, CDM `6117055101` "HC MRI BRAIN W/O CONTRAST" maps to CPT 70551. The CDM row hit by a 70553 lookup is "HC MRI IAC'S W AND W/O CONTRAST LIMITED". — [MRF][MRF]

### Inferences
- **Re-derive code systems.** A pipeline should re-derive the code system from the code's pattern instead of trusting `code|i|type`: `[A-V]\d{4}` is HCPCS II, `\d{4}[A-Z]` is CPT Category II/III or PLA, and `\d{5}` is CPT Category I. It should also normalize code formats: strip `MS-`, zero-pad revenue codes to 4 digits, and convert NDCs to 11-digit 5-4-2 form. Otherwise a lookup by `J3391` labeled HCPCS, or by DRG `470`, silently misses.
- **Shoppable prices are split across row families.** The gross charge and cash price for a shoppable CPT exist only on CDM rows, via the CPT crosswalk in `code|2`. Payer contract rates for the same CPT live on separate CPT rows. A consumer API must join the two families by CPT code, and must handle one CPT mapping to several CDM codes: CPT 70551 maps to two CDM lines with gross $4,026.95 and $4,729.11.
- **Normalize modifier strings.** Treat modifiers as an unordered set, and split on `|`.

### Gaps
- I did not cross-check codes against official CPT, HCPCS, MS-DRG or NDC reference files (licensing and network limits), so code validity beyond pattern matching is unverified.

## Prices: fill rates, methodology, percentage/algorithm-only rates, suspicious values, notes

### Takeaway
Dollar amounts are present in 99.5% of populated payer cells. Nearly half of those dollars are *derived* by multiplying a percent-of-charges by the line's gross charge. The algorithm field is never used. The v3.0 allowed-amount fields are almost empty. Gross and cash prices exist only on the 21% of rows that are chargemaster lines, and cash is a flat 75% of gross. The main hidden complexity is that a single payer often has 2–4 rates for the same item. The rates differ by place of service, length of stay, stop-loss thresholds, or "All Other contract terms", and those conditions appear only in free-text notes.

### Cited Findings
- **Fill rates across the 2,257,168 non-empty item×plan cells** — [MRF][MRF]:
  - negotiated_dollar: 2,245,714 (99.5%)
  - negotiated_percentage: 1,102,922 (48.9%)
  - negotiated_algorithm: **0**
  - methodology: 2,256,948
  - median, p10 and p90: **60 each**
  - count: 1,102,702
  - additional_payer_notes: 1,827,786 (81.0%)
- **How each rate is expressed:**
  - dollar only: 1,154,246 cells (51.1%)
  - dollar + percentage: 1,091,468 (48.4%)
  - percentage only, with no dollar: 11,454 (0.51%). Of these, 11,174 have a count, 60 have medians, and 220 have neither (the modifier rows).
  - algorithm: never.
  - — [MRF][MRF]
- **Derived dollars match exactly.** On all 1,091,468 dollar + percentage cells, which are all CDM rows, `negotiated_dollar` = round(`gross` × `pct`/100, 2) with no mismatches. — [MRF][MRF] (05_checks.py)
- **Methodology distribution:**
  - percent of total billed charges: 1,102,702 (48.85%)
  - fee schedule: 765,675 (33.92%)
  - case rate: 388,467 (17.21%)
  - per diem: 104
  - null: 220
  - other: 0
  - By row family: CDM rows are 100% percent-of-charges. CPT rows are mostly fee schedule (765,651) or case rate (174,587). MS-DRG rows are mostly case rate (213,866) with 3,942 percent-of-charges and 104 per diem.
  - — [MRF][MRF]
- **Gross and cash** are populated only on the 18,344 CDM rows (21.1% of rows). Every CPT, MS-DRG, RC and LOCAL row lacks both. Cash equals 75.0% of gross on 17,138 rows, and on nearly all the rest once rounding is allowed for. The 66 rows where cash equals gross are the $0.01 rows. — [MRF][MRF]
- **Gross charge statistics:** min $0.01, median $484.57, p99 $67,939.95, max $453,535.81 ("HC LIVING LIVER ACQUISITION"). 66 rows have a $0.01 placeholder gross, e.g. "HC LEAVE OF ABSENCE", "INV NIVOLUMAB 100 MG/10 ML…" (investigational drug) and "HC PHP DAY PROGRAM". 572 rows are under $1. — [MRF][MRF]
- **Negotiated dollar statistics:** min $0.01, median $425.47, max $5,230,305 (HCPCS `J3391` "Inj atidarsagene autotemcel" for SelectHealth Med Individual ACA). 199 cells are at least $999,999, all fee-schedule rates on 11 HCPCS gene-therapy codes, e.g. J1411 Hemgenix at $4,278,594.60, J3394 lovotibeglogene and J3392 exagamglogene. These look like real prices, not placeholders. 4,511 cells are $0.01: 4,291 come from $0.01 gross multiplied by a percentage, and 220 are a fee schedule for "Inj heparin sodium per 10 u". There are no zeros, negatives or 999999999-style sentinels. — [MRF][MRF]
- **Percentages:** range 1.2–150, median 72. The most common values are 72 (184,950 cells), 85 (165,352) and 42.4 (130,224). 18 cells exceed 100: all are 150% for the bilateral modifier `50` row. No values are ≤1, so no decimal-encoded percentages appear. — [MRF][MRF]
- **Sanity checks:**
  - min > max: 0 rows.
  - negotiated dollar > gross: 0 cells.
  - p10 > median or median > p90: 0 cells.
  - 12 cells have p10 = median = p90.
  - 35 cells with count "1 through 10" still publish medians.
  - **Negotiated dollar > discounted cash: 328,854 cells**, all CDM percent-of-charges rows for the 19 plans paying more than 75% of charges (e.g. 85%, 90%). For those plans the posted cash price beats the insured rate.
  - — [MRF][MRF]
- **Min and max are per row, not per item.** On 86,275 rows, `standard_charge|min` and `standard_charge|max` equal the min and max of that row's own dollar values. On the other 610 rows they are percentages (see the schema section). Because one item is split across many rows, the same CPT shows different "max" values on different rows. CPT 99281 facility shows max $254, $294 or $309 depending on the row. The de-identified min on CDM rows is often driven by Donor Connect's 1.2% inpatient contract: 9,210 of 18,344 CDM rows have min = 1.2% of gross. — [MRF][MRF]
- **Notes vocabulary.** There are 23,717 distinct payer notes, the longest 243 characters. 810,181 notes are several notes pipe-joined, sometimes with `" | "` and sometimes with `"|"`. Categories:
  - "All Other contract terms" plus no-remittance: 752,104
  - null: 429,382
  - CDM no-remittance: 339,364
  - "Rate applies to facility place of service": 280,836
  - "Rate applies to non-facility place of service": 275,220
  - stop-loss clauses: 116,440, e.g. "Stop-loss discount of 48.2000 percent applies when charges exceed 77301.00"
  - other: 53,094
  - "Zero remittances … 12 months prior to posting the file": 10,134
  - LOS thresholds: 374, e.g. "Rate applies when LOS is less than 3.00 days."
  - modifier adjustment: 220
  - — [MRF][MRF]
- **Notes encode revenue-code scope.** Some notes say which revenue codes a percentage applies to, e.g. `15011: RC 0360-0360|15011: RC 0480-0481|15011: RC 0750-0750`, `80053:0450-0459` and `99284: Rev 0450`. These come in inconsistent mini-syntaxes (`RC 0360`, `RC0360`, `Rev 0450`, `0450-0459`). — [MRF][MRF]
- **Duplicate-variant rows.** After collapsing to a natural item key, 325,932 item×payer×plan combinations have 2–4 distinct rates (325,850 have 2, 71 have 3 and 11 have 4):
  - 276,369 are distinguished only by notes, e.g. facility versus non-facility place of service for professional fees, LOS thresholds, or stop-loss variants.
  - 46,820 differ in both notes and methodology, e.g. an MS-DRG case rate plus a percent-of-charges alternative.
  - 2,743 have nothing distinguishing them except the value. About 95% of these are CDM rows; the rest are MS-DRG, CPT, RC and LOCAL.
  - — [MRF][MRF] (04_rates.py)

### Inferences
- **Most payer rates can't be compared directly.** About 49% of payer "dollar" values are line-item percent-of-charges amounts that apply only "under All Other contract terms", meaning they apply only when a claim is not paid under the plan's case rate or fee schedule. These amounts are not comparable to CPT fee-schedule or DRG case-rate dollars for the same service. An API that takes min/median/max over all dollar values for a CPT would mix incompatible quantities. For MRI 70551, the range would run from $48.32 (Donor Connect, 1.2% of charges) to $4,256.20. The rate's provenance (derived from percent-of-charges, or a direct contract amount) should be a first-class field.
- **Expose rate variants.** The conditions that select between variants (place of service, LOS, stop-loss threshold, revenue-code scope) are machine-meaningful but buried in free text. A pipeline should parse known patterns into structured columns such as `pos` ∈ {facility, non-facility}, `los_lt_days`, `stoploss_pct`, `stoploss_threshold` and `rc_scope`, and keep the raw note.
- **Treat the de-identified min/max as untrustworthy.** In this file they are per row, sometimes in percent, and dominated by a niche payer (an organ procurement contract). Recompute min and max from cleaned, de-duplicated, comparable dollar rates.

### Gaps
- Without claims data I could not judge whether the fee schedule amounts are realistic. The allowed-amount fields that would allow that check are almost entirely blank.

## Example lookups a consumer-facing API would need

### Takeaway
For common shoppable services, a usable answer requires stitching three row families together:
- the CDM row, for gross and cash;
- CPT facility rows, for contract dollars from 8–50 plans;
- CPT professional rows, for 18 government-program and ACA plans, with separate facility and non-facility place-of-service rates.

For maternity and knee replacement there is no CDM row at all, so there is no gross charge or cash price for those CPT codes. At most 74 of 92 plans (43 payers) have any dollar amount for a given imaging or lab code, and only 50 plans have a direct contract-level dollar amount.

### Cited Findings
All figures are from [MRF][MRF] (06_lookups.py and 07_examples.py). "Facility $" means the range of CPT- or DRG-level negotiated dollar amounts across plans, with the plan count and the median of each plan's lowest rate. "Plans with any $" counts all row families, including percent-of-charges amounts derived on CDM rows.

| Code | Service | Gross (CDM) | Cash (CDM) | Facility $ range (plans; median plan) | Professional $ (18 plans) | Plans with any $ / payers |
|---|---|---|---|---|---|---|
| 70551 | MRI brain w/o | $4,026.95 and $4,729.11 (2 CDM lines) | $3,020.21 / $3,546.83 | $231.73–$1,179.00 (50; $654) | $69.44 (facility POS) / $125.79 (non-facility) | 74 / 43 |
| 70553 | MRI brain w/o & w/ | $5,833.02 | $4,374.77 | $342.37–$2,212.00 (50; $1,023) | $107.16 / $210.79 | 74 / 43 |
| 72148 | MRI lumbar w/o | $4,126.60 | $3,094.95 | $231.73–$1,269.00 (50; $654) | $69.44 / $121.08 | 74 / 43 |
| 45378 | Diagnostic colonoscopy | $3,056.41 | $2,292.31 | $874.02–$3,205.62 (46 of 48; $1,159) | $163.38 | 74 / 43 |
| 80053 | Comprehensive metabolic panel | $95.82 | $71.86 | $9.41–$95.00 (49; $13.49) | $10.56 | 74 / 43 |
| 99213 | Office visit, est. low | $380.37 | $285.28 | $202.35–$241.44 (8) | $64.24 / $87.15 | 73 / 42 |
| 99214 | Office visit, est. moderate | $449.60 | $337.20 | $120.00–$340.33 (9) | $94.90 / $123.45 | 74 / 43 |
| 59400 | Routine obstetric care | none | none | $1,876.44–$22,439.24 (8 plans, 2 payers, all with multiple variants) | $2,326.99 | 26 / 11 |
| 59510 | Cesarean global | none | none | $6,431.67–$24,923.76 (8 plans, 2 payers) | $2,572.16 | 26 / 11 |
| 27447 | Total knee arthroplasty | none | none | $3,091.16–$27,280.55 (27 plans, 12 payers; $12,334.90) | $199.11–$1,866.65 | 27 / 12 |
| MS-470 | Major hip/knee joint replacement w/o MCC | none | none | $12,904.78–$56,976.00 (39 plans, 16 payers; $26,640) | n/a | 39 / 16 |
| MS-807 | Vaginal delivery w/o sterilization/D&C w/o CC/MCC | none | none | $3,675.92–$11,761.76 (52 plans, 26 payers; $6,018); 18 plans have 2–3 variants | n/a | 52 / 26 |
| MS-871 | Septicemia w/o MV >96h w/ MCC | none | none | $12,995.77–$48,526.16 (39 plans, 16 payers; $21,561.75) | n/a | 39 / 16 |

- **Tiers in the 70551 facility rates:**
  - About $231.73 for Medicaid plans, TriWest and Aetna MA HMO.
  - $241.59 for most Medicare Advantage plans. These are labeled "case rate".
  - $245.86–$269.03 for SelectHealth ACA plans, and $254.90 for Aetna MA PPO.
  - $654.00 for SelectHealth Commercial, CHP, FEHBP, SelectCare, SelectValue and SelectShare, and for Intermountain Caregiver Plan. These are "fee schedule".
  - $1,064.00 for most employer, TPA, UHC commercial, PEHP Advantage, Deseret Mutual and Regence BlueOption/Cardiac Care plans.
  - $1,179.00 for Regence FEHBP and Traditional.
  - — [MRF][MRF]
- **Professional rates come in pairs.** Each of the 18 plans with professional rates has two values distinguished only by notes: "Rate applies to facility place of service" and "Rate applies to non-facility place of service". For 70551 the pair is $69.44 and $125.79. — [MRF][MRF]
- **Variants on MS-807.** For example, SelectHealth Commercial has 3 case rates: $4,831.52, $6,018.00 and $9,433.48. The notes distinguish them by LOS ("Rate applies when LOS is less than 3.00 days.") and by stop-loss provisions ("Stop-loss discount of 48.2000 percent applies when charges exceed 20764.80"). About 14 employer and TPA plans also carry a percent-of-charges alternative for the same DRG (60–76%) with no dollar amount. — [MRF][MRF]
- **Raw wide-row excerpt** (CDM row for 70551, truncated after the first 3 of 92 payer blocks):
  ```
  HC MRI BRAIN W/O CONTRAST,6117055101,CDM,70551,CPT,611,RC,,,facility,inpatient,,,,4026.95,3020.21,48.32,3624.26,,2899.4,72,,,,,0,percent of total billed charges,"Rate only applies when calculated under All Other contract terms | No historical remittance data available for this CDM code type under the specified payer/plan, as remittances do not itemize at the CDM level.",2557.11,63.5,,,,,0,percent of total billed charges,"Rate only applies when ...",3221.56,80,,,,,0,percent of total billed charges,"No historical remittance data ..."
  ```
  — [MRF][MRF]
- **Raw MS-470 row excerpt.** Gross and cash are blank. Min $12,904.78 and max $56,976 are followed by sparse case rates:
  ```
  MAJOR HIP AND KNEE JOINT REPLACEMENT ...WITHOUT MCC,MS-470,MS-DRG,,,,,,,facility,inpatient,,,,,,12904.78,56976,,,,,,,,,,,54100.8,,,,,,,case rate,Stop-loss discount of 63.5000 percent applies when charges exceed 189352.80,,,...,12904.78,,,,,,,case rate,,13808.12,...
  ```
  — [MRF][MRF]

### Inferences
- **What a consumer endpoint like `GET /price?code=70551&plan=…` needs:**
  - CPT-to-CDM crosswalk joins, because gross and cash live only on CDM lines.
  - Separate facility and professional components, with professional split by place of service.
  - A rule for whether a percent-of-charges CDM dollar is an "All Other" fallback or the primary contract term.
  - An explicit "no data for your plan" response for the roughly 18–20 plans with no rate for the code.
- **Show total-episode ranges.** The spread inside a single hospital is large: about 5× across plans for 70551 facility ($231.73–$1,179.00), and up to 4.4× for MS-470. Several plans have multiple valid rates, so the API should present ranges with the conditions attached, not a single number.

### Gaps
- The file does not say which variant applies to a typical patient, e.g. the LOS distribution or how often stop-loss is triggered, so an expected price cannot be computed from the MRF alone.

## Transformation: wide to tall size, Parquet conversion, parsing gotchas

### Takeaway
Converting to tall gives 2,257,168 non-empty item×plan rows out of 7.99M possible cells. Removing the wide layout's Cartesian duplication leaves 2,056,054 distinct rate rows across 51,112 distinct items. In Parquet (zstd) the normalized items and rates tables total 5.7 MB, 68.6× smaller than the 389.6 MB CSV. The denormalized tall table is 6.6 MB (59×). The same tall data written back as CSV is 646.9 MB, 1.66× larger than the wide CSV. DuckDB does the whole conversion in about 9 seconds with about 3.8 GB peak RSS.

### Cited Findings
- **Row counts:**
  - wide rows: 86,885
  - payer-plan combos: 92
  - tall rows if every cell were emitted: 7,993,420
  - tall rows with any payer data: 2,257,168
  - distinct items under a natural key (case-insensitive description + 4 codes and types + setting + billing class + modifiers + drug unit and type): 51,112. With case-sensitive descriptions the count is 51,733.
  - distinct rate tuples after de-duplication: 2,056,054 (−8.9%)
  - distinct item×payer×plan: 1,730,029
  - — [MRF][MRF] (02_to_tall.py, 04_rates.py)
- **Duplicate rows.** Rows per natural item key: 27,384 keys appear once, 17,777 twice, 5,730 three times, 748 eight times, and 11 keys 32 times (ED and critical care codes 99281–99283, 99285, 99291, 99292 and G0380–G0384). Inside the 32-row groups, each payer's rate alternates in a binary pattern: SelectHealth CHP switches between $242 and $294 every 4 rows, Commercial every 8, and FEHBP ($213/$259) every 16. That is a 2^5 Cartesian product of five independent two-rate payers. — [MRF][MRF]
- **Output sizes (DuckDB 2.0.1, zstd)** — [MRF][MRF]:
  - `items.parquet`: 1,205,612 B
  - `rates.parquet`: 4,472,399 B
  - `tall_denorm.parquet`: 6,572,763 B
  - `items_dedup.parquet`: 696,222 B
  - `rates_dedup.parquet`: 4,557,389 B
  - For comparison: gzip of the original is 9,759,945 B, and the tall denormalized CSV is 646,924,634 B.
- **Performance.** DuckDB end to end took 8.8 s on 4 threads with a peak RSS of 3.8 GB. For comparison, pandas `read_csv(skiprows=2, dtype=str)` of the full wide file took 5.8 s, used 0.91 GB of DataFrame memory and peaked at 2.2 GB RSS. — [MRF][MRF] (09_pandas_gotchas.py)
- **Gotchas observed:**
  1. Reading with the default header (row 1) produces 847 columns, of which 838 are "Unnamed". You must parse rows 1–2 as metadata and use row 3 as the header (`skiprows=2` or `skip=2`).
  2. pandas type inference turns the revenue-code column `code|3` into float64, so `420` becomes `420.0` and zero-padding is lost. `code|4` stays a string only because of hyphenated and space-padded NDCs. Read everything as VARCHAR and type it explicitly.
  3. The attestation statement is a 1,000-character header whose value is `TRUE`. Detect it by prefix.
  4. License state is encoded in the header name (`license_number|UT`).
  5. Payer and plan names live only in headers. They must be split on `|`, which is safe in this file but not guaranteed, and the allowed-amount headers have a different arity (`median_amount|payer|plan`, 3 parts, versus `standard_charge|payer|plan|field`, 4 parts).
  6. Notes reuse `|` internally as a multi-note separator (810,181 cells), in both `" | "` and `"|"` forms.
  7. Trailing spaces in codes, so trim everything.
  8. The same item spans several rows (Cartesian expansion), so de-duplicate on a natural key, not on row number.
  9. Descriptions vary in case for the same MS-DRG.
  - — [MRF][MRF]
- **Reusable conversion script.** This is `02_to_tall.py`, run as `python -I 02_to_tall.py <mrf.csv> <outdir>`. It needs `pip install duckdb`. It reads rows 1–3 with the stdlib, loads everything as VARCHAR, unpivots each payer/plan block with UNION ALL, casts numbers safely, and writes normalized, denormalized and de-duplicated Parquet. — [SCRIPTS][SCRIPTS]

```python
"""Convert a CMS v3.0 *wide* CSV MRF into tall Parquet with DuckDB.
Usage: python -I 02_to_tall.py <mrf.csv> <outdir>
Outputs: meta.json, items.parquet, rates.parquet, tall_denorm.parquet, items_dedup.parquet, rates_dedup.parquet
"""
import csv, json, sys, time, os
import duckdb

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
t0 = time.time()

# 1. rows 1-3 with the stdlib csv module (they are not part of the table)
csv.field_size_limit(10**9)
with open(src, newline='', encoding='utf-8-sig') as f:   # -sig strips a BOM if present
    r = csv.reader(f)
    h1, v1, h3 = next(r), next(r), next(r)
meta = {}
for k, v in zip(h1, v1):
    k = k.strip()
    if not k:
        continue
    if k.lower().startswith('to the best of its knowledge'):
        k = 'attestation'
    meta[k] = v.strip()
for k in list(meta):                                     # license_number|UT -> state in header
    if k.lower().startswith('license_number|'):
        meta['license_state'] = k.split('|', 1)[1].strip()
        meta['license_number'] = meta.pop(k)
json.dump(meta, open(f'{outdir}/meta.json', 'w'), indent=1)

# 2. classify row-3 headers: fixed item columns vs payer|plan columns
PLAN_FIELDS = {'negotiated_dollar': 'negotiated_dollar', 'negotiated_percentage': 'negotiated_percentage',
               'negotiated_algorithm': 'negotiated_algorithm', 'methodology': 'methodology',
               'median_amount': 'median_amount', '10th_percentile': 'p10_amount',
               '90th_percentile': 'p90_amount', 'count': 'allowed_count',
               'additional_payer_notes': 'additional_payer_notes'}
fixed, plans = [], {}
for col in h3:
    p = [x.strip() for x in col.split('|')]
    if p[0].lower() == 'standard_charge' and len(p) == 4:           # standard_charge|payer|plan|field
        plans.setdefault((p[1], p[2]), {})[PLAN_FIELDS[p[3].lower()]] = col
    elif p[0].lower() in PLAN_FIELDS and len(p) == 3:                # median_amount|payer|plan etc.
        plans.setdefault((p[1], p[2]), {})[PLAN_FIELDS[p[0].lower()]] = col
    else:
        fixed.append(col)

def q(c): return '"' + c.replace('"', '""') + '"'               # identifier (headers are untrusted)
def s(v): return "'" + v.replace("'", "''") + "'"               # string literal
def clean(c): return f"NULLIF(TRIM({q(c)}), '')"
def num(c): return f"TRY_CAST(REPLACE(REPLACE(NULLIF(TRIM({q(c)}), ''), '$', ''), ',', '') AS DOUBLE)"

con = duckdb.connect()
con.execute("SET memory_limit='8GB'; SET threads=4; SET preserve_insertion_order=true")

# 3. load the wide table, everything as VARCHAR (never let the sniffer guess types)
con.execute(f"""CREATE TABLE wide AS SELECT row_number() OVER () AS item_id, *
  FROM read_csv({s(src)}, skip=2, header=true, all_varchar=true, delim=',', quote='"', escape='"',
                strict_mode=true, max_line_size=10000000, sample_size=-1)""")
nwide = con.execute("SELECT count(*) FROM wide").fetchall()[0][0]

# 4. items table
code_cols = sorted({c.split('|')[1] for c in fixed if c.lower().startswith('code|')}, key=int)
item_sel = ['item_id', f"{clean('description')} AS description"]
for i in code_cols:
    item_sel += [f"{clean(f'code|{i}')} AS code_{i}", f"UPPER({clean(f'code|{i}|type')}) AS code_{i}_type"]
for c in ['billing_class', 'setting', 'drug_type_of_measurement', 'modifiers', 'additional_generic_notes']:
    if c in fixed: item_sel.append(f"{clean(c)} AS {c}")
for c, alias in [('drug_unit_of_measurement', 'drug_unit_of_measurement'), ('standard_charge|gross', 'gross_charge'),
                 ('standard_charge|discounted_cash', 'discounted_cash'), ('standard_charge|min', 'deidentified_min'),
                 ('standard_charge|max', 'deidentified_max')]:
    if c in fixed: item_sel.append(f"{num(c)} AS {alias}")
con.execute(f"CREATE TABLE items AS SELECT {', '.join(item_sel)} FROM wide")
con.execute(f"COPY items TO {s(outdir + '/items.parquet')} (FORMAT parquet, COMPRESSION zstd)")

# 5. rates: one SELECT per payer/plan, UNION ALL, keep rows with any payer data
parts = []
for (payer, plan), cols in plans.items():
    sel = ["item_id", f"{s(payer)} AS payer_name", f"{s(plan)} AS plan_name"]
    for f_ in ['negotiated_dollar', 'negotiated_percentage', 'median_amount', 'p10_amount', 'p90_amount']:
        sel.append(f"{num(cols[f_])} AS {f_}" if f_ in cols else f"NULL::DOUBLE AS {f_}")
    for f_ in ['negotiated_algorithm', 'methodology', 'allowed_count', 'additional_payer_notes']:
        expr = clean(cols[f_]) if f_ in cols else 'NULL::VARCHAR'
        sel.append(f"{'LOWER(' + expr + ')' if f_ == 'methodology' else expr} AS {f_}")
    sel.append(f"{clean(cols['negotiated_dollar'])} AS negotiated_dollar_raw")   # audit failed casts
    anycol = ' OR '.join(f"{clean(c)} IS NOT NULL" for c in cols.values())
    parts.append(f"SELECT {', '.join(sel)} FROM wide WHERE {anycol}")
con.execute("CREATE TABLE rates AS " + "\nUNION ALL\n".join(parts))
con.execute(f"COPY (SELECT * EXCLUDE (negotiated_dollar_raw) FROM rates ORDER BY item_id, payer_name, plan_name) "
            f"TO {s(outdir + '/rates.parquet')} (FORMAT parquet, COMPRESSION zstd)")
con.execute(f"COPY (SELECT * FROM rates WHERE negotiated_dollar_raw IS NOT NULL AND negotiated_dollar IS NULL) "
            f"TO {s(outdir + '/bad_dollar_values.csv')} (HEADER)")

# 6. denormalized tall (closest to the CMS tall layout)
con.execute(f"""COPY (SELECT i.*, r.* EXCLUDE (item_id, negotiated_dollar_raw) FROM rates r JOIN items i USING (item_id)
                ORDER BY item_id, payer_name, plan_name) TO {s(outdir + '/tall_denorm.parquet')} (FORMAT parquet, COMPRESSION zstd)""")

# 7. de-duplicate the Cartesian expansion: natural item key + distinct rate tuples
NATKEY = ["upper(description)"] + [f"code_{i}" for i in code_cols] + [f"code_{i}_type" for i in code_cols] + \
         ["setting", "billing_class", "modifiers", "drug_unit_of_measurement", "drug_type_of_measurement"]
con.execute(f"CREATE TABLE ikey AS SELECT item_id, dense_rank() OVER (ORDER BY {', '.join(NATKEY)}) AS item_key FROM items")
con.execute(f"""COPY (SELECT DISTINCT ON (k.item_key) k.item_key, i.* EXCLUDE (item_id, deidentified_min, deidentified_max)
                FROM items i JOIN ikey k USING (item_id) ORDER BY k.item_key, i.item_id)
                TO {s(outdir + '/items_dedup.parquet')} (FORMAT parquet, COMPRESSION zstd)""")
con.execute(f"""COPY (SELECT DISTINCT k.item_key, r.* EXCLUDE (item_id, negotiated_dollar_raw) FROM rates r JOIN ikey k USING (item_id)
                ORDER BY ALL) TO {s(outdir + '/rates_dedup.parquet')} (FORMAT parquet, COMPRESSION zstd)""")
print(json.dumps({'wide_rows': nwide, 'plans': len(plans),
                  'tall_rows': con.execute("SELECT count(*) FROM rates").fetchall()[0][0],
                  'seconds': round(time.time() - t0, 1)}))
```

### Inferences
- **Tall is the right storage format, as normalized Parquet.** Use a `rates` fact table keyed by item_key, payer and plan, plus a variant attribute, alongside `items`, `plans` and notes dimensions. Do not use tall CSV. CMS's own tall CSV layout would roughly double the file size.
- **The variant is part of the primary key.** De-duplication must happen before computing any statistics. Otherwise items split across 32 rows are over-weighted 32×, and "the" rate for a plan is ambiguous. Because 2,743 groups have different values with no distinguishing attribute, the pipeline needs a `variant_seq` key, and should treat such groups as a range rather than a single value.
- **DuckDB fits on a laptop.** A file this size needs about 4 GB of RAM in DuckDB. Larger systems' wide files, with hundreds of payer blocks, would grow mostly in width. The UNION ALL unpivot scales linearly with the number of plans.

### Gaps
- I didn't test a JSON-format MRF or the CMS tall CSV variant, so the gotchas above are specific to the wide CSV.

## Overall: data quality issues and pipeline lessons from this one file

### Takeaway
This is close to a best-case v3.0 file: it is parseable, enum-valid and numerically clean. It still needs substantial semantic cleaning before anyone can query it reliably. The biggest problems:
- items are duplicated across rows (Cartesian expansion of rate variants);
- rate conditions exist only in free-text notes;
- code systems are mislabeled;
- half of all "negotiated dollars" are percent-of-charges amounts derived per line;
- gross and cash appear only on chargemaster lines;
- the new v3.0 allowed-amount fields are essentially empty.

### Cited Findings
Data quality issues, by severity for an API — all from [MRF][MRF] unless noted:
1. **Cartesian row expansion.** 86,885 rows hold only 51,112 distinct items. 59,501 rows sit in duplicate groups (case-sensitive key), the largest of 32 rows. The tall rows contain 8.9% exact duplicate rate tuples, and 325,932 item×plan pairs have multiple rates.
2. **Variant conditions only in notes.** Place of service, LOS thresholds, stop-loss provisions, revenue-code scope and the "All Other contract terms" fallback all appear only in notes. There are 23,717 distinct note strings, 810,181 of them pipe-joined.
3. **Code-type mislabeling and format drift:**
   - 12,559 HCPCS II codes typed as CPT, with HCPCS never used;
   - local `ATP##` codes typed as CPT;
   - an `MS-` prefix on every DRG;
   - 3-digit versus 4-digit revenue codes;
   - NDCs in 11-digit, 10-digit and hyphenated forms, with trailing spaces.
4. **Gross and cash only on CDM lines.** They exist on just 21.1% of rows. Cash is a flat 75% of gross. There is no gross or cash price at all for codes without a CDM line, such as 27447, 59400, 59510 and the DRGs.
5. **Allowed amounts effectively absent.** Only 60 of about 1.1M percent-of-charges cells have median, p10 and p90 values. The rest report count = 0 with a note.
6. **De-identified min/max unreliable.** They are per row rather than per item, they hold percentages on 610 rows, and on 9,210 CDM rows the min is driven by a 1.2% organ procurement contract.
7. **Conditional-requirement failures.** 220 cells on 12 code-less modifier rows have a percentage but no methodology and no count.
8. **Placeholder-like values.** 66 gross charges and 4,511 negotiated rates are $0.01. No zeros or negatives appear.
9. **Payer and plan naming.** 45 payer strings include aliases (`EMI` and `EMI Health`; `UofU` and `Healthy U`). "Commercial" is used as a plan name 20 times. Employer groups appear as plans. 17 plans contain only ER rows. 26 plans exactly duplicate another plan's rates.
10. **Minor issues.** Description casing differs within the same DRG. Modifier sets appear in different orders. There are trailing spaces in codes and the address, 10 cells with an en dash (UTF-8, even though the file sniffs as ASCII), CRLF line endings, a non-ISO date (`8/5/2026`, which CMS accepts), and stale "Estimated allowed amount" wording in 60 notes.

### Inferences
Lessons for building the pipeline:
- **Parse defensively but plainly.** Use a strict RFC 4180 reader with UTF-8 and all columns as strings. Treat rows 1–2 as a metadata block whose width matches the data. Classify headers by token pattern, and expect the two arities. Never let type inference touch code columns.
- **Model items properly.** Build a natural item key and de-duplicate. Store CDM-to-standard-code crosswalks as their own relation. Re-derive the code system from the code pattern and normalize formats. Keep both the raw and the normalized code.
- **Make rate variants first-class.** Each rate record should carry methodology, provenance (direct dollar versus derived from percent × gross), a parsed condition set (POS, LOS, stop-loss, revenue-code scope, "All Other" fallback) and the raw note. Compute ranges per variant class, not across all of them.
- **Recompute derived fields.** Ignore the file's min/max. Compute de-identified min, max and medians from cleaned, comparable, de-duplicated dollar rates. Flag $0.01 values, percentages over 100, and negotiated rates above cash.
- **Canonicalize payers and plans with a curated crosswalk.** Map to payer organization × product type × network, keep the raw strings, and store shared rate schedules once.
- **Expose coverage honestly.** Report how many plans have usable dollar amounts per code: at most 74 of 92 for common imaging and labs, and as few as 26–27 for maternity and knee replacement. Return "percent of charges only" or "no data" states explicitly.
- **Run semantic validation beyond the CMS schema.** This file would largely pass form-and-manner checks while still having the problems above. Track per-file quality metrics (duplicate ratio, mislabeled code share, allowed-amount fill, notes entropy) so you can detect regressions between monthly refreshes.
- **Storage is cheap.** Normalized Parquet is about 5.7 MB for a 390 MB CSV. Wide-to-tall conversion takes under 10 seconds per hospital file with DuckDB, so the engineering effort belongs in semantics, not throughput.

### Gaps
- This is one file from one health system. I can't say how typical these patterns are, such as Cartesian expansion, HCPCS-as-CPT, or count = 0 everywhere, without profiling more files. Running the same scripts on a handful of other systems' v3.0 files would be the obvious next step.
- I didn't have claims or remittance data to check whether the published rates match what is actually paid.
