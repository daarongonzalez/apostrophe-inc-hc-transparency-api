# Data Formats and Code Systems: CMS Hospital MRF Templates, TiC Payer Schemas, and the Code Systems Inside Them (as of 2026-12-13)

Research method note: Primary sources were read directly from cloned GitHub repos (CMSgov/hospital-price-transparency @ master, last commit 2026-11-24; CMSgov/hpt-validator @ main, last commit 2026-12-03; CMSgov/hpt-validator-cli; CMSgov/hpt-tool; CMSgov/price-transparency-guide @ master tag v2.2.1 plus the unreleased `develop-v3.0` and `v3.0/*` branches, last commit 2026-12-09; CMSgov/price-transparency-guide-validator; HL7/UTG and HL7/carin-bb terminology metadata). Non-GitHub sites (cms.gov, ama-assn.org, federalregister.gov, nubc.org, ada.org) were not reachable from this session's shell or the fetch tool. For those I used web search result summaries only, and the session's web-search budget ran out partway through. Claims that rest only on search summaries are marked "(search summary)" and should be checked against the primary page before anyone relies on them.

---

## 1. CMS Hospital Price Transparency (HPT) template versions: what exists, when each was or is required, and what changed

### Takeaway
The CMS HPT repo has exactly five machine-readable versions: 2.0.0, 2.1.0, 2.2.0, 2.2.1 (a JSON-schema-only patch) and 3.0.0. No "v1.1" or "v2.0.1" exists in the repo history. v3.0.0 is the current required template: it took effect Jan 1, 2026, and CMS began enforcing it April 1, 2026. v3.0 adds attestation, attester name, Type 2 NPIs, and median/10th/90th percentile allowed amounts with a count, and it removes the v2.2 "estimated allowed amount". As of December 2026 no later version has been published. The CY2027 OPPS final rule (Nov 2026) contains only an RFI on standardizing the data.

### Cited Findings
- **Repository start:** the first commit, "Initial Release", is dated 2023-11-13. It shipped "V2.0 HPT CSV Sample Format (Tall/Wide)" and a JSON schema, and VERSION.md read `2.0.0`. No commit or file in the full history references v1.1 or 2.0.1 — [CMSgov/hospital-price-transparency commit history](https://github.com/CMSgov/hospital-price-transparency/commits/master), [Initial Release commit b365d71](https://github.com/CMSgov/hospital-price-transparency/commit/b365d71)
- **Version map, from the archived v2 schema README:**
  - **V2.0.0** is the "CY2024 OPPS/ASC Final Rule Version". Its JSON schema "does not include 'conditional' checks".
  - **V2.1.0** is the "July 1, 2024 Implementation date" schema and embeds the conditional checks for July 1, 2024.
  - **V2.2.0** is the "January 1, 2025 Implementation date" schema and includes all data elements and conditional checks for 7/1/2024 and 1/1/2025.
  - **V2.2.1** (dated 3/19/2025) is "a patch update to the V2.2.0 JSON schema that clarifies the error output when there are issues with how the hospital has encoded the `code_information` object."
  — [v2_README.md](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/JSON/schemas/v2_README.md)
- **V3.0.0:** described as the "January 1, 2026 Implementation date _New – 1/1/2026_". It "includes all data dictionary technical specifications ... effective beginning 1/1/2026 and enforced beginning 4/1/2026" — [JSON schemas README](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/schemas/README.md)
- **The CSV "version" value lags the data dictionary version.** v2.1 and v2.2 CSV files still use the V2.0.0 templates (row 2 holds `2.0.0`). The validator's CSV logic expects encoded version `2.0.0` when validating against 2.1.* or 2.2.* rules, and `3.0.0` for 3.0.*. For JSON, it accepts "2.0.0"/"2.1.0" under v2.1 rules and "2.0.0"/"2.2.0"/"2.2.1" under v2.2 rules — [CsvValidator.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/validators/CsvValidator.ts), [JsonValidator.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/validators/JsonValidator.ts)
- **Compliance timeline (CY2024 OPPS/ASC final rule):** hospitals had to adopt a CMS template and encode a subset of elements by **July 1, 2024**, and all required elements by **January 1, 2025**. The elements due Jan 1, 2025 were Estimated Allowed Amount, Drug Unit of Measurement, Drug Type of Measurement and Modifiers. All other elements (MRF date, template version, affirmation, hospital name/location/address/licensure, gross, discounted cash, payer, plan, methodology, negotiated dollar/percentage/algorithm, notes, de-identified min/max, description, setting, code, code type) were due July 1, 2024 — [IMPLEMENTATION_TIMELINE.md](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/IMPLEMENTATION_TIMELINE.md)
- **CY2026 OPPS/ASC final rule (FR 2025-11-25):** changes are "effective January 1, 2026, with CMS enforcement beginning April 1, 2026".
  - New elements: Attestation statement (45 CFR 180.50(a)(3)(iii)), Attester Name ((a)(3)(iv)), Type 2 organizational NPI(s) ((b)(2)(i)(A)), Median allowed amount, 10th percentile, 90th percentile and Count of allowed amounts ((b)(2)(ii)(C)(2)).
  - Removed elements: Affirmation Statement and Estimated Allowed Amount.
  — [IMPLEMENTATION_TIMELINE.md](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/IMPLEMENTATION_TIMELINE.md)
- **v2.2 to v3.0 changes, per CMS's update guide:**
  - The affirmation becomes an attestation with new required text. In JSON the object is renamed to `attestation`, with attributes `attestation` and `confirm_attestation`.
  - New required `attester_name` (string) and `type_2_npi` (list of strings).
  - New code types `CMG` and `MS-LTC-DRG`.
  - `hospital_location` is renamed `location_name`.
  - Any item with payer/plan must carry at least one payer-specific charge.
  - `estimated_amount` is removed. `median_amount`, `10th_percentile`, `90th_percentile` and `count` are added.
  - JSON-only: an optional `setting` on the Modifier Information object, an optional `modifier_code` array on the Standard Charge object, and drug `unit` becomes a number type.
  — [UPDATE_GUIDE.md](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/UPDATE_GUIDE.md)
- **Schema diff (computed from the five JSON schemas, all JSON Schema draft-07):**
  - v2.0.0 `payers_information` already listed `estimated_amount`. v2.1.0 dropped it (it was not yet required for July 2024). v2.2.0 re-added it, together with `drug_information` (unit, type) and `modifier_information` (description, code, modifier_payer_information).
  - v3.0.0 root `required` = hospital_name, standard_charge_information, last_updated_on, location_name, hospital_address, type_2_npi, license_information, attestation, version.
  - v3.0.0 `payers_information` = payer_name, plan_name, additional_payer_notes, standard_charge_dollar/algorithm/percentage, median_amount, 10th_percentile, 90th_percentile, count, methodology.
  — [V2.0.0 schema](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/JSON/schemas/V2.0.0_Hospital_price_transparency_schema.json), [V2.1.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/JSON/schemas/V2.1.0_Hospital_price_transparency_schema.json), [V2.2.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/JSON/schemas/V2.2.0_Hospital_price_transparency_schema.json), [V2.2.1](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/JSON/schemas/V2.2.1_Hospital_price_transparency_schema.json), [V3.0.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/schemas/V3.0.0_Hospital_price_transparency_schema.json)
- **"Nine 9s" sentinel guidance was withdrawn.** Until 2025-05-22, the v2.2 data dictionary told hospitals to "encode 999999999 (nine 9s)" in estimated_amount when claims history was insufficient. Commit 86f0f0b replaced that text with a pointer to the guidance implementing the President's Executive Order ("Making America Healthy Again by Empowering Patients with Clear, Accurate, and Actionable Healthcare Pricing Information"). The validator still raises a `CsvNineNinesAlert` ("Nine 9s used for ...") — [commit 86f0f0b](https://github.com/CMSgov/hospital-price-transparency/commit/86f0f0b), [CsvNineNinesAlert.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/alerts/CsvNineNinesAlert.ts)
- **Repo activity since v3.0.0:**
  - v3 docs were added on 2025-12-02, and v2 material moved to `archive/`.
  - v3 examples were added on 2025-12-23 and updated on 2026-04-29.
  - "Standardize name of Additional Payer-Specific Notes" landed 2026-06-09.
  - A documentation reorganization happened 2026-11-19, and a consumer-friendly-display README was added 2026-11-24.
  - None of these created a new version.
  — [commit history](https://github.com/CMSgov/hospital-price-transparency/commits/master)
- **CY2027 OPPS/ASC rule:** released Nov 4, 2026. For price transparency it includes an "RFI: Standardization and Comparability of Hospital Price Transparency Data". Search did not surface any finalized new HPT data elements for CY2027 (search summary) — [HFMA CY2027 OPPS final rule summary](https://www.hfma.org/wp-content/uploads/2026/11/510160-CY-2027-OPPS-ASC-Final-Rule-Summary.pdf), [CMS CY2027 OPPS fact sheet](https://www.cms.gov/newsroom/fact-sheets/calendar-year-2027-hospital-outpatient-prospective-payment-system-opps-ambulatory-surgical-center-0)
- **Consumer-friendly display:** the repo also hosts a voluntary "shoppable services" sample file (`SS_Sample_Format.xlsx`) with a data dictionary PDF, for the separate 45 CFR 180.60 consumer-friendly display requirement. Its use is optional — [repo README](https://github.com/CMSgov/hospital-price-transparency/blob/master/README.md)

### Inferences
- An ingestion pipeline must still parse v2.0.0, v2.1.0, v2.2.0 and v2.2.1 files as well as v3.0.0. Many hospitals' files go stale, and CSV v2.x files all say "2.0.0" regardless of which data dictionary (2.1 or 2.2) they follow. Infer the dictionary from the columns present (`estimated_amount`, `drug_*`, `modifiers`) rather than from the version string. After April 1, 2026, any file without `type_2_npi`/`attester_name`/`median_amount` is non-compliant, but it may still be the newest file a hospital publishes.
- Map `estimated_amount` (v2.2; possibly the 999999999 sentinel) and `median_amount` (v3) to separate fields in the normalized model. They are not semantically equivalent: the first is an average of historical payments, the second a median with 10th/90th percentiles and a count.

### Gaps
- I found no evidence of a "v1.1" or "v2.0.1" template. If those labels appear in third-party material, they may refer to CMS's pre-2024 voluntary sample formats on cms.gov, which I could not reach.
- I could not read the full CY2027 OPPS final rule text to confirm that it finalized no HPT data-element changes.

---

## 2. The three layouts (JSON, CSV "tall", CSV "wide"): header structure, placeholders, required vs conditional fields

### Takeaway
Both CSV layouts use a fixed three-row header:
- **Row 1** holds general data element names. One of them is the full attestation sentence used as a column header.
- **Row 2** holds their values.
- **Row 3** holds item/charge column headers, and data starts at row 4.

The two CSV layouts differ only in where payer and plan go:
- **Tall** has `payer_name`/`plan_name` columns, giving one row per item × payer × plan.
- **Wide** puts payer and plan inside pipe-delimited column headers (`standard_charge|[payer]|[plan]|negotiated_dollar`). Every payer-plan combination must carry all nine payer-specific columns.

JSON is a nested object tree validated by a draft-07 JSON schema.

### Cited Findings
- **CSV general rules:**
  - Files must be "plaintext data separated only by commas" (RFC 4180).
  - Don't insert "N/A" or other indicators for blanks.
  - "All 'Numeric' data elements must be positive numbers unless otherwise specified. Entering a negative number or '0' will generate a deficiency."
  - Spaces around pipes and differences in case are tolerated ("valid values are case-insensitive").
  - "Do not repeat column headers in row 1 and 3."
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **v3.0.0 Tall template, verbatim:**
  - Row 1: `hospital_name,last_updated_on,version,location_name,hospital_address,license_number|[state],type_2_npi,"To the best of its knowledge and belief, this hospital has included all applicable standard charge information ... algorithm or formula.",attester_name`
  - Row 2: `,,3.0.0,...`
  - Row 3: `description,code|[i],code|[i]|type,modifiers,setting,drug_unit_of_measurement,drug_type_of_measurement,standard_charge|gross,standard_charge|discounted_cash,payer_name,plan_name,standard_charge|negotiated_dollar,standard_charge|negotiated_percentage,standard_charge|negotiated_algorithm,median_amount,10th_percentile,90th_percentile,count,standard_charge|methodology,standard_charge|min,standard_charge|max,additional_generic_notes`
  — [V3.0.0_Tall_CSV_Format_Template.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/templates/V3.0.0_Tall_CSV_Format_Template.csv)
- **v3.0.0 Wide template, row 3, verbatim:** `description,code|[i],code|[i]|type,modifiers,setting,drug_unit_of_measurement,drug_type_of_measurement,standard_charge|gross,standard_charge|discounted_cash,standard_charge|[payer_name]|[plan_name]|negotiated_dollar,standard_charge|[payer_name]|[plan_name]|negotiated_percentage,standard_charge|[payer_name]|[plan_name]|negotiated_algorithm,median_amount|[payer_name]|[plan_name],10th_percentile|[payer_name]|[plan_name],90th_percentile|[payer_name]|[plan_name],count|[payer_name]|[plan_name],standard_charge|[payer_name]|[plan_name]|methodology,additional_payer_notes|[payer_name]|[plan_name],standard_charge|min,standard_charge|max,additional_generic_notes` — [V3.0.0_Wide_CSV_Format_Template.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/templates/V3.0.0_Wide_CSV_Format_Template.csv)
- **Placeholders.** There are four: `[state]` (two-letter code, e.g. `license_number|CA`), `[i]` (1, 2, 3 ... matching the code and code-type pairs), `[payer_name]` and `[plan_name]`.
  - Nine Wide-format elements carry payer and plan in the header: negotiated_dollar, negotiated_percentage, negotiated_algorithm, median, 10th, 90th, count, methodology and additional_payer_notes.
  - "If a hospital encodes one payer and plan combination into any of the nine ... headers, the remaining payer-specific headers for that payer and plan combination are also required to be included in row 3."
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Real Wide header from the CMS v3 example:**
  - `standard_charge|Platform Health Insurance|PPO|negotiated_dollar, ... median_amount|Platform Health Insurance|PPO, ... additional_payer_notes|Platform Health Insurance|PPO, standard_charge|Region Health Insurance|HMO|negotiated_dollar, ...`
  - Sample row: `MRI of brain (no contrast),611,RC,70551,CPT,,outpatient,,,1200,1080,400,,,,,,,fee schedule,,250,,,,,,,fee schedule,,250,400,`
  — [V3.0.0_Wide_CSV_Format_Example.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/examples/CSV/Wide%20Format%20Examples/V3.0.0_Wide_CSV_Format_Example.csv)
- **Real Tall rows from the CMS v3 example:**
  - Row 2 (general values): `West Mercy Hospital,4/1/2026,3.0.0,West Mercy Hospital|West Mercy Surgical Center,"12 Main Street, Fullerton, CA 92832|23 Ocean Ave, San Jose, CA 94088",50056,0000000001 | 0000000002 | 0000000003,TRUE,Leigh Attester,...`
  - Data rows include:
    - `MRI of brain (no contrast),611,RC,70551,CPT,outpatient,,,1200,1080,Platform Health Insurance,PPO,,400,,,,,,,250,400,fee schedule,`
    - `ER level 3,450,RC,99283,CPT,outpatient,,,4000,3600,Platform Health Insurance,PPO,,,80,,12000.12,5123.74,16784.22,299,,,percent of total billed charges,`
    - `Aspirin 81 milligram chewable tablet,10135-0729-62,NDC,,,both,1,UN,2,1.5,Platform Health Insurance,PPO,,0.75,...`
    - A modifier-only row: `Bilateral procedure,,,,,both,,,,,Platform Health Insurance,PPO,50,,150,...`
  - The example also adds an optional `general_contract_provisions` column to row 1.
  — [V3.0.0_Tall_CSV_Format_Example.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/examples/CSV/Tall%20Format%20Examples/V3.0.0_Tall_CSV_Format_Example.csv)
- **General data elements (row 1):**
  - `hospital_name` (legal business name).
  - `last_updated_on` (ISO 8601 required; M/D/YYYY and MM/DD/YYYY also accepted in CSV).
  - `version`.
  - `location_name` (pipe-separated if several).
  - `hospital_address` (pipe-separated, in the same order as locations; required at least for inpatient facilities and stand-alone EDs).
  - `type_2_npi` (pipe-separated).
  - `license_number|[state]` (the value may be blank, but the state must be in the header).
  - `attester_name`.
  - The attestation statement as a header, with value true/false. "true" is required for regulatory compliance.
  - Only blanks in the license number are accepted.
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Type 2 NPI rule:** include all active Type 2 NPIs whose primary taxonomy code starts with "28" (hospital) or "27" (hospital unit), and exclude other Type 2 NPIs — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **v2.x CSV headers differ from v3.0:**
  - Row 1 uses `hospital_location` and the affirmation text ("To the best of its knowledge and belief, the hospital has included all applicable standard charge information ... as of the date indicated.").
  - There is no `type_2_npi` or `attester_name`.
  - Row 3 carries `estimated_amount` (Tall) or `estimated_amount|[payer_name]|[plan_name]` (Wide) where v3 has the percentile and count columns. Wide also places `additional_payer_notes|[payer]|[plan]` after `additional_generic_notes`.
  — [V2.0.0_Tall_CSV_Format_Template.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/CSV/templates/V2.0.0_Tall_CSV_Format_Template.csv), [V2.0.0_Wide_CSV_Format_Template.csv](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/CSV/templates/V2.0.0_Wide_CSV_Format_Template.csv)
- **JSON v3.0 structure:**
  - The root holds `hospital_name`, `last_updated_on`, `version`, `location_name[]`, `hospital_address[]`, `license_information{license_number?, state}`, `attestation{attestation, confirm_attestation, attester_name}`, `type_2_npi[]`, `standard_charge_information[]` and optional `modifier_information[]`.
  - Each `standard_charge_information` item holds `description`, optional `drug_information{unit(number), type}`, `code_information[{code,type}]` and `standard_charges[]`.
  - Each `standard_charges` entry holds `setting` (required), `minimum`, `maximum`, `gross_charge`, `discounted_cash`, `modifier_code[]`, `payers_information[]` and `additional_generic_notes`.
  - Each `payers_information` entry holds `payer_name`, `plan_name`, `methodology` (all required), plus `standard_charge_dollar|percentage|algorithm` (at least one), `median_amount`, `10th_percentile`, `90th_percentile`, `count` and `additional_payer_notes`.
  — [JSON Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/README.md)
- **The v3 schema encodes `count` as a string with pattern `^(0|1 through 10|1[1-9]|[2-9]\d+|[1-9]\d{2,})$`** — [V3.0.0 schema](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/schemas/V3.0.0_Hospital_price_transparency_schema.json)
- **JSON v3 example item, verbatim from CMS:** `{"description":"Cesarean section without sterilization with mcc","code_information":[{"code":"786","type":"MS-DRG"}],"standard_charges":[{"setting":"inpatient","payers_information":[{"payer_name":"Platform Health Insurance","plan_name":"PPO","methodology":"case rate","standard_charge_algorithm":"Allowed amount = $8,000 + MAX (0, ($3,000 x (covered days - 4))","median_amount":11000,"10th_percentile":8000,"90th_percentile":17000,"count":"1 through 10"}]}]}`. A modifier object example: `{"description":"Bilateral procedure","code":"50","setting":"both","modifier_payer_information":[{"payer_name":"Platform Health Insurance","plan_name":"PPO","description":"150% payment adjustment ..."}]}` — [v3_json_format_example.json](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/examples/JSON/v3_json_format_example.json)
- **Optional elements:**
  - `financial_aid_policy` and `general_contract_provisions` go in row 1 (CSV) or at the JSON root. In JSON, `general_contract_provisions` is an array of `{payer_name?, plan_name?, provisions}`.
  - `billing_class` goes in row 3 (CSV) or on the standard charge object (JSON), with recommended values "professional", "facility" and "both".
  — [JSON Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/README.md), [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **The 12 CSV conditional requirements (v3.0), in brief:**
  1. A payer-specific charge requires payer, plan and methodology. Conversely, in Tall, a payer or plan requires at least one payer-specific charge.
  2. Any standard charge requires a code and code-type pair, which need not be in `code|1`.
  3. Code and code type must be paired.
  4. Methodology "other" requires notes.
  5. Every item needs at least one of gross, discounted cash, or negotiated dollar/percentage/algorithm.
  6. A negotiated dollar amount requires min and max.
  7. A percentage or algorithm requires `count`.
  8. A percentage or algorithm requires 10th, median and 90th unless count is "0".
  9. Count "0" requires an explanation in notes.
  10. Code type NDC requires drug unit and drug type.
  11. A modifier encoded without an item needs a description plus a charge or notes.
  12. Drug unit and drug type must be paired.
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **The validator decides Tall vs Wide by checking whether both `payer_name` and `plan_name` columns exist.** If that answer conflicts with whether payer/plan-bearing headers exist, it raises `AmbiguousFormatError`. It normalizes headers by splitting on "|", trimming, and comparing case-insensitively — [CsvValidator.ts `areMyColumnsTall`](https://github.com/CMSgov/hpt-validator/blob/main/src/validators/CsvValidator.ts), [CsvHelpers.ts `sepColumnsEqual`](https://github.com/CMSgov/hpt-validator/blob/main/src/validators/CsvHelpers.ts)

### Inferences
- **Parsing recipe for CSV:**
  - Read rows 1 and 2 as key/value metadata, matching the attestation or affirmation column by prefix "To the best of its knowledge".
  - Read row 3 as the schema and tokenize each header on "|" with trim and lower-case.
  - Classify Wide headers by the first token (`standard_charge`, `median_amount`, `10th_percentile`, `90th_percentile`, `count`, `additional_payer_notes`, `estimated_amount`) and the last token (`negotiated_dollar` | `negotiated_percentage` | `negotiated_algorithm` | `methodology`). The middle two tokens are payer and plan.
  - Unpivot Wide into the same long shape as Tall, one record per item × payer-plan.
  - Payer names in Wide headers can themselves contain commas (quoted) or stray spaces. The validator tolerates spaces around pipes, so the parser must too.
- **Type handling.** `count` must be stored as a string or enum plus an integer, because of "1 through 10". `drug_unit_of_measurement` is numeric. Percentages are whole numbers (70.5 means 70.5%). Location and address lists are pipe-delimited and positionally aligned.

### Gaps
- None material for the template mechanics. Real-world deviations (invalid headers, Excel files) are covered in sections 4 and 9.

---

## 3. Methodology, setting, billing class, and how negotiated percentage, algorithm and the estimated/allowed amounts interact

### Takeaway
`methodology` is an enum with five values: case rate, fee schedule, percent of total billed charges, per diem, other. `setting` is inpatient, outpatient or both. `billing_class` is an optional recommended value: professional, facility or both. Hospitals must compute a dollar amount whenever they can, for example a percentage of a known fee schedule. Only charges that genuinely cannot be expressed in dollars go to percentage or algorithm.

In v2.2, such charges required an "estimated allowed amount" (average historical payment). In v3.0 they instead require median, 10th and 90th percentile allowed amounts plus a count. These are computed from EDI 835 remittances over 12–15 months, excluding $0 remittances, with "1 through 10" masking small counts.

### Cited Findings
- **Methodology definitions:**
  - `case rate`: "A flat rate for a package of items and services triggered by a diagnosis, treatment, or condition for a designated length of time."
  - `fee schedule`: based on a fee schedule (Medicare, Medicaid, commercial, workers comp). "For standard charges based on a percentage of a known fee schedule, the dollar amount should be calculated and encoded in the ... Dollar Amount data element."
  - `percent of total billed charges`: a percentage of total billed charges.
  - `per diem`: "The per day charge."
  - `other`: requires a detailed explanation in notes.
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Enums in the v3 JSON schema:** methodology `["case rate","fee schedule","percent of total billed charges","per diem","other"]`; setting `["inpatient","outpatient","both"]` — [V3.0.0 schema](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/JSON/schemas/V3.0.0_Hospital_price_transparency_schema.json)
- **Percentage vs dollar:** "If a payer-specific negotiated charge dollar can be calculated, for example if the payer-specific negotiated charge is 70% of a known fee schedule, calculate the dollar amount and encode the [dollar] ... If the payer-specific negotiated charge is a percentage for which a dollar amount cannot be calculated or is a base rate modified by a percentage, encode the ... Percentage ... (70.5% is to be entered as '70.5' and not '.705')." — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Allowed amounts (v3):**
  - Hospitals "must use EDI 835 ERA transaction data or an alternative equivalent source."
  - The look-back is "no less than 12 months and no longer than 15 months prior to posting."
  - "If the calculated percentile falls between two observed allowed amounts (... n is an even number), the allowed amount will be the next highest observed value. Hospitals should exclude $0 dollar remittances."
  - Count values are "0", "1 through 10", or whole numbers of 11 or more with no thousands separator.
  — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Estimated amount (v2.2):** "Estimated allowed amount means the average dollar amount that the hospital has historically received from a third party payer for an item or service. If the standard charge is based on a percentage or algorithm, the MRF must also specify the estimated allowed amount." — [v2.2 CSV Data Dictionary](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/archive/documentation/CSV/v2.2_README.md)
- **De-identified min and max** are "determined from the set of negotiated standard charge dollar amounts" across all payers. They are required whenever a negotiated dollar amount is encoded (conditional requirement #6) — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **General contract provisions:** claim-level "stop-loss," "lesser-than," carve-out and outlier provisions belong in the optional `general_contract_provisions`. "If a contract provision applies to a specific item or service, use the ... Algorithm data element and encode the median, 10th, and 90th percentile allowed amounts and count." — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Drug units:** valid drug type-of-measurement values are GR (grams), ME (milligrams), ML (milliliters), UN (unit), F2 (international unit), EA (each) and GM (gram), "based on ... National Drug Code and National Council for Prescription Drug Programs" — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Contrast with TiC.** TiC's `negotiated_type` has a different enum: negotiated, derived, fee schedule, percentage, per diem. TiC's `billing_class` is professional, institutional or both, where HPT uses "facility". In TiC v2.0+, `setting` is required on each negotiated price — [TiC in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/README.md)

### Inferences
- In a normalized API, keep a single `rate_type` dimension, and keep source enums verbatim alongside it. One mapping example: HPT "case rate" to "bundle/case", HPT "percent of total billed charges" to TiC "percentage", HPT "facility" to TiC "institutional".
- Always expose `negotiated_dollar` separately from `negotiated_percentage`, `negotiated_algorithm` (free text) and the allowed-amount distribution (median/p10/p90/count). Treat the distribution as the comparable "expected price" for percentage and algorithm contracts.
- Median, p10 and p90 are empirical remittance statistics, not contract terms. Provenance should flag them as "historical allowed amounts".

### Gaps
- No standard CMS crosswalk exists between HPT methodology and TiC negotiated_type. The mapping above is my inference.

---

## 4. Discovery: cms-hpt.txt, footer link, file naming, how reliable these are in practice, and typical hospital file sizes

### Takeaway
Since Jan 1, 2024, each hospital website must host `cms-hpt.txt` at the domain root. It has five key/value lines per location: `location-name`, `source-page-url`, `mrf-url`, `contact-name`, `contact-email`. The site must also carry a footer link labeled "Price Transparency". MRFs should be named `<EIN>[-<NPI>]_<hospital-name>_standardcharges.(csv|json)`.

In practice, an independent crawl from Dec 7, 2026 found that:
- **Discovery is mostly workable but noisy.** About 82% of rows have a cms-hpt.txt found. About 10% of rows are blocked by bot protection (HTTP 403/202), and about 4% return 404.
- **Files are often not at the root.** About 19% of txt URLs are hosted off-root.
- **Many MRF URLs are not files at all.** Only about 64% of MRF URLs follow the naming convention, and many `mrf-url` values are ASPX or vendor download pages.
- **Hospital MRFs are usually tens to hundreds of MB.** The median is about 33 MB, but there is a long tail to tens of GB.

### Cited Findings
- **CMS TXT generator instructions:**
  - "beginning January 1, 2024, each hospital must ensure that the public website it selects to host its machine-readable file (MRF) establishes and maintains ... A TXT file in the root folder that includes: The hospital location name that corresponds to the MRF; The source page URL that hosts the MRF; A direct link to the MRF (the MRF URL); and Hospital point of contact information."
  - Also required: "A link in the footer on its website, including but not limited to the homepage, that is labeled 'Price Transparency' and links directly to the publicly available webpage that hosts the link to the MRF."
  - "Name the file 'cms-hpt.txt'", placed at the root of the domain (e.g. https://hospital.com/cms-hpt.txt).
  - Multi-location hospitals repeat the five attributes for each inpatient location and stand-alone ED.
  — [hpt-tool txt-generator.jsx](https://github.com/CMSgov/hpt-tool/blob/main/src/pages/txt-generator.jsx), [TXT File Generator (live)](https://cmsgov.github.io/hpt-tool/txt-generator/)
- **Exact cms-hpt.txt format** as the generator emits it (one block per location):
  ```
  location-name: Example Hospital East
  source-page-url: https://example.com/price-transparency
  mrf-url: https://example.com/files/123456789_example-hospital-east_standardcharges.json
  contact-name: Jon Snow
  contact-email: jsnow@example.com
  ```
  The template is `location-name: ${name}\nsource-page-url: ${sourcePageUrl}\nmrf-url: ${mrfUrl}\ncontact-name: ${contactName}\ncontact-email: ${contactEmail}`. CMS's own example 2 shows a vendor-hosted source page (`https://vendor.com/hospital-price-transparency-files/links/samplehospital.aspx`) — [txt-generator.jsx](https://github.com/CMSgov/hpt-tool/blob/main/src/pages/txt-generator.jsx)
- **File naming.** The CMS File Naming Wizard builds `${ein}${-npi?}_${name}_standardcharges.${csv|json}` with `EIN_REGEX = /^\d{2}-?\d{7}$/` and `NPI_REGEX = /^\d{10}$/`. The validator's `validateFilename` uses `/^(\d{2}\-?\d{7})(\-\d{10})?(_.+_)(standardcharges)\.(csv|json)$/i` — [wizard.jsx](https://github.com/CMSgov/hpt-tool/blob/main/src/pages/wizard.jsx), [filename.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/filename.ts)
- **Independent crawl (Moqri-Lab "Hospital Price Transparency Hub", MIT code, crawled 2026-12-07).**
  - Scope: "All 6,166 active Medicare-certified hospitals (5,845 covered by the price transparency rule; 321 exempt: federal, and some state psychiatric)."
  - Method: it records every cms-hpt.txt field and does an HTTP HEAD on each MRF.
  - When live sites refuse bots, it falls back to Internet Archive or Common Crawl copies.
  - It builds a CCN-to-EIN crosswalk "read from price-file names (`<EIN>_<name>_standardcharges`)".
  — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)
- **My tabulation of that catalog's `data/catalog.csv`** (6,423 rows = hospital × price file; third-party data, methodology-dependent):
  - **cms-hpt.txt found:** in 5,256 rows (from a live site in 5,035; archive copies for most of the rest).
  - **Access issues recorded:** 565 "refused automated access (HTTP 403)", 236 "no cms-hpt.txt (HTTP 404)", 107 "refused automated access (HTTP 202)", 65 TLS certificate errors, 55 "returned a web page instead of a text file", 35 timeouts, 7 HTTP 429.
  - **Match status:** matched 4,848; blocked 676; no-hpt-txt 202; low-confidence 193; no-domain 116.
  - **Location of the txt file:** 4,961 of 6,134 txt URLs were at the domain root. The others were at paths such as `/wp-content/uploads/2024/10/cms-hpt.txt` or CDN hosts.
  - **Naming convention:** 3,380 of 5,250 MRF URLs matched the convention.
  - **Detected MRF formats:** csv 3,242; json 1,094; zip 516; html 27; xlsx 14; xls 1.
  - **MRF HTTP status:** 4,515 returned 200, 271 returned 206, 61 returned 404, 47 returned 403. 467 servers refused HEAD.
  — [Moqri-Lab/hospitals data/catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **Hospital MRF sizes** from the same catalog (HEAD Content-Length, n=3,837 files): median 33.1 MB, p75 156 MB, p90 469 MB, p99 about 3.3 GB, max about 36.8 GB — [Moqri-Lab/hospitals data/catalog.csv](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **Vendor link pages.** The catalog shows real cms-hpt.txt entries whose `mrf-url` points to vendor dynamic pages, e.g. `apps.para-hcfs.com/PTT/FinalLinks/Reports.aspx?...`, `hospitalpricedisclosure.com/download.aspx?pi=...` and a Craneware API host (`apim.services.craneware.com`). One hospital served `cms-hpt.html` instead of .txt — [Moqri-Lab/hospitals CATALOG.md](https://github.com/Moqri-Lab/hospitals/blob/main/CATALOG.md)
- **Another parser's file sizes:** an open-source Rust HPT parser reports converting "a 2.5 GB wide CSV file (2.2 million records)" — [digitalashes/hpt-parser-rs](https://github.com/digitalashes/hpt-parser-rs)
- **TiC has a robots.txt rule; HPT does not.** TiC requires that neither robots.txt nor a meta tag block indexing of MRF pages. I found no equivalent robots rule in HPT docs. That matters because the HPT crawl data shows widespread bot blocking — [price-transparency-guide README](https://github.com/CMSgov/price-transparency-guide/blob/master/README.md)

### Inferences
- **Discovery strategy:** (1) seed domains from POS/Hospital General Information plus health-system mappings; (2) fetch `/cms-hpt.txt`, then fall back to `www.` variants and to the footer "Price Transparency" link; (3) parse key/value blocks leniently (case, whitespace, BOM, HTML wrappers); (4) resolve `mrf-url`, which may be a landing page, ZIP or vendor ASPX endpoint, through redirects and content sniffing; (5) record ETag, Last-Modified and in-file `last_updated_on` for change detection.
- **Budget for polite crawling.** Expect roughly 10% bot-blocked sites. Respect ToS and avoid bypassing protections; the Moqri catalog explicitly says "bot protection is never bypassed".
- **The EIN in compliant filenames is a free join key** (EIN to hospital) that is not otherwise in the CSV/JSON payload.

### Gaps
- No official CMS statistic on cms-hpt.txt adoption or compliance was retrievable from this session. The figures above come from one independent crawl and depend on its domain-matching method.
- I could not confirm whether CMS has published a central MRF registry.

---

## 5. CMS validator tooling (online and CLI): what it checks, reuse in a pipeline, license and language

### Takeaway
CMS publishes three components, all in TypeScript/Node and released into the public domain under CC0:
- a validation library, `@cmsgov/hpt-validator` v2.6.1, which streams CSV via PapaParse and JSON via @streamparser/json with AJV;
- a CLI, `@cmsgov/hpt-validator-cli` v1.12.0;
- a static online validator in `hpt-tool`.

They check headers, enums, numeric formats, placeholders, the conditional rules and version-specific schemas for 2.0.0/2.1.0/2.2.0/3.0.0, and they report errors and alerts. The library exposes per-row callbacks, so it can serve directly as a pipeline validation and extraction stage. The TiC validator is separate: a C++/RapidJSON core inside a Node wrapper, Apache-2.0, run via Docker.

### Cited Findings
- **The validator library:**
  - npm `@cmsgov/hpt-validator`, version 2.6.1, `"license": "CC0-1.0"`.
  - Dependencies include `papaparse`, `@streamparser/json`, `ajv`, `ajv-formats`, `semver` and `lodash`.
  - LICENSE.md: "public domain within the United States ... CC0 1.0 Universal".
  - Latest commits (2026-12-03): "Handle stream errors when validating JSON" and "Allow leading and trailing spaces for license number header".
  — [hpt-validator package.json](https://github.com/CMSgov/hpt-validator/blob/main/package.json), [LICENSE.md](https://github.com/CMSgov/hpt-validator/blob/main/LICENSE.md)
- **Pipeline-friendly API.** `CsvValidationOptions` has `maxErrors`, `onValueCallback(value, errors, alerts)` (per row) and `onMetadataCallback(headerColumns, headerRow, errors, alerts)`. `JsonValidationOptions` has `onValueCallback(val, pathPrefix, key, errors, alerts)` and `onMetadataCallback`. Supported versions: `allowedVersions = ["2.0.0","2.1.0","2.2.0","3.0.0"]` — [types.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/types.ts), [CsvValidator.ts](https://github.com/CMSgov/hpt-validator/blob/main/src/validators/CsvValidator.ts)
- **Error classes show what it checks:**
  - ColumnMissing, DuplicateColumn, DuplicateHeaderColumn, HeaderBlank, HeaderColumnMissing, ProblemsInHeader, Placeholder.
  - AllowedValues, InvalidDate, InvalidNumber, InvalidStateCode, InvalidVersion, RequiredValue, MinRows, AmbiguousFormat.
  - CodePairMissing, ChargeWithPayerPlan, DollarNeedsMinMax, ItemRequiresCharge, OtherMethodologyNotes, PercentageAlgorithmEstimate, NotesRequired, DrugInformationRequired, ModifierMissingInfo.
  - Alerts: NineNines, EstimatedAmount, FalseAffirmation/FalseAttestation, VersionMismatch.
  - Separate per-version JSON schemas live in `src/schemas/v2.0.0.json` ... `v3.0.0.json`.
  — [hpt-validator src/errors/csv](https://github.com/CMSgov/hpt-validator/tree/main/src/errors/csv), [src/alerts](https://github.com/CMSgov/hpt-validator/tree/main/src/alerts)
- **Recent rule changes in the validator** include: "CSV: Add MS-LTC-DRG to list of code types for v3" (2026-04-28), "Handle rows that are shorter than expected" (2026-04-24), "ignoring blank headers" (2026-08-18), "validate MM/DD/YYYY dates in UTC" (2026-08-13) and "License Number header is case insensitive" (2026-11-12) — [hpt-validator commits](https://github.com/CMSgov/hpt-validator/commits/main)
- **CLI:**
  - Install with `npm install -g @cmsgov/hpt-validator-cli`. Usage: `cms-hpt-validator [options] <filepath> <version>`, where version is one of "v2.1", "v2.2", "v3.0".
  - Options: `-f csv|json`, `-o table|json`, `-e <error-limit>` (default 1000; 0 = all), `-d` debug.
  - It auto-detects `.csv`, `.json`, `.csv.gz` and `.json.gz`.
  - JSON output contains `{file, version, timestamp, valid, errorCount, alertCount, errors:[{path, field, message}], alerts:[...]}`.
  - Known limitation: it can run out of memory when there are many errors.
  - package.json: version 1.12.0, CC0-1.0.
  — [hpt-validator-cli README](https://github.com/CMSgov/hpt-validator-cli/blob/main/README.md)
- **Online validator:** at https://cmsgov.github.io/hpt-tool/online-validator/. It runs in the browser from the `hpt-tool` repo (JavaScript/Vite), which also hosts the File Naming Wizard and TXT File Generator — [hpt-tool](https://github.com/CMSgov/hpt-tool), [repo README links](https://github.com/CMSgov/hospital-price-transparency/blob/master/README.md)
- **GitHub stars and activity** (GitHub search API, 2026-12-13): hospital-price-transparency 145 stars (pushed 2026-11-24); hpt-tool 20; hpt-validator-cli 10; hpt-validator 5 (pushed 2026-12-03) — [CMSgov/hospital-price-transparency](https://github.com/CMSgov/hospital-price-transparency), [CMSgov/hpt-tool](https://github.com/CMSgov/hpt-tool), [CMSgov/hpt-validator-cli](https://github.com/CMSgov/hpt-validator-cli), [CMSgov/hpt-validator](https://github.com/CMSgov/hpt-validator)
- **TiC validator:**
  - npm package `cms-mrf-validator` v2.2.0, Apache-2.0. It bundles RapidJSON and TCLAP (C++) and requires Docker.
  - Commands: `validate <data-file>`, `from-url <data-url>`, `update` (pulls the latest schemas from the CMS repo).
  - The README says the tool "tests for attributes required ... and for syntax errors, but does not test the accuracy of the data" and works on files "of any size".
  - 44 stars.
  — [price-transparency-guide-validator](https://github.com/CMSgov/price-transparency-guide-validator), [price-transparency-guide README](https://github.com/CMSgov/price-transparency-guide/blob/master/README.md)
- **Community ports:** CC0-licensed Rust ports of the HPT validator and CLI exist (digitalashes/hpt-validator-rs, hpt-validator-cli-rs, created late 2026, 1 star each) — [digitalashes/hpt-validator-rs](https://github.com/digitalashes/hpt-validator-rs)

### Inferences
- Because the library is CC0, it can be embedded in or forked into a commercial pipeline without attribution obligations.
- Practical pattern: run it as a Node worker over the stream. Use `onValueCallback` to emit normalized rows alongside their row-level errors, and store the validator version and error counts as a data-quality score per file.
- Rows that fail validation should still be retained (flagged), not dropped, since most real files are partially non-compliant.

### Gaps
- I did not benchmark validator throughput on multi-GB files.

---

## 6. Transparency in Coverage (TiC) payer schemas: files, structures, enums, versions, 2025–2026 changes, upcoming v3.0, and sizes

### Takeaway
**Current schema (v2.x).** The current TiC technical guide is schema **v2.2.1** (April 2026). It defines a required In-Network Rates file, a required Out-of-Network Allowed Amounts file, and a Table of Contents (index) file. Schema 2.0.0 (Oct 2025) was a breaking change:
- It removed separate provider-reference files and inline `provider_groups`. Only in-file integer `provider_group_id` references remain.
- It added a required `setting` on each negotiated price.
- It added `plan_sponsor_name` and `severity_of_illness`.

According to a CMS technical clarification (search summary), files published for March 2026 onward must comply with schema 2.0.

**Next schema (v3.0).** The Departments finalized new TiC rules (CMS-9882-F) in October 2026. CMS's draft **schema v3.0** (unreleased `develop-v3.0` branch) restructures everything:
- One In-network Rate file per provider network, a required Table of Contents, quarterly cadence, and attestations.
- Structured payment provisions (outlier and stop-loss), capitation objects, and `service_code_sets` replacing CSTM-00.
- Allowed Amount files per market segment with an 11-claim threshold.
- New Taxonomy (Oct 1, 2027) and Utilization (July 1, 2028) files.
- Phase 1 files first post on April 1, 2027.

**Sizes.** Single payer files run from GB to TB, and a payer's monthly dataset can be tens to hundreds of TB.

### Cited Findings
- **Required files:**
  - "There are two required machine-readable files ... In-Network Negotiated Rates ... Out-Of-Network Allowed Amounts", plus the optional Table of Contents.
  - Files must be served over HTTPS in a non-proprietary format (JSON, XML or YAML; not PDF or XLSX).
  - They must be updated monthly with `last_updated_on`.
  — [price-transparency-guide README](https://github.com/CMSgov/price-transparency-guide/blob/master/README.md)
- **File naming (v2.x):**
  - Single-plan: `<YYYY-MM-DD>_<payer or issuer name>_<plan name>_<file type name>.<ext>`, e.g. `2020-01-05_issuer-abc_healthcare-100_in-network-rates.json`.
  - Multi-plan: the TOC is named `<YYYY-MM-DD>_<payer or issuer name>_index.<ext>`, and in-network/allowed-amount files then have no naming standard.
  — [price-transparency-guide README](https://github.com/CMSgov/price-transparency-guide/blob/master/README.md)
- **In-network file (v2.2.1):**
  - Root: `reporting_entity_name`, `reporting_entity_type`, `issuer_name`, `plan_name`, `plan_id_type` ("ein" | "hios"), `plan_id`, `plan_sponsor_name`, `plan_market_type` ("group" | "individual"), `in_network[]`, `provider_references[]`, `last_updated_on`, `version`.
  - In-network object: `negotiation_arrangement` ("ffs" | "bundle" | "capitation"), `name`, `billing_code_type`, `billing_code_type_version`, `severity_of_illness`, `billing_code`, `description`, `negotiated_rates[]`, `bundled_codes[]`, `covered_services[]`.
  - Negotiated rate details: `provider_references[]` (provider_group_id integers) and `negotiated_prices[]`.
  - Negotiated price: `negotiated_type` ("negotiated" | "derived" | "fee schedule" | "percentage" | "per diem"), `negotiated_rate`, `expiration_date` (9999-12-31 if none), `service_code[]` (CMS place-of-service; CSTM-00 = all), `billing_class` ("professional" | "institutional" | "both"), `setting` ("inpatient" | "outpatient" | "both"), `billing_code_modifier[]`, `additional_information`.
  - Provider reference: `provider_group_id` (integer), `network_name[]`, `provider_groups[{npi[], tin{type: ein|npi, value, business_name}}]`. `"npi": [0]` is used for TIN-level contracts.
  — [in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/README.md), [in-network-rates.json](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/in-network-rates.json)
- **billing_code_type enum (v2.2.1 schema):** CPT, HCPCS, ICD, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, NDC, HIPPS, LOCAL, EAPG, CDT, RC, CSTM-ALL. The custom billing_code `CSTM-00` means "all codes" of a type — [in-network-rates.json](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/in-network-rates.json)
- **Example v2 in-network JSON (CMS sample, abridged):** `{"reporting_entity_name":"medicare","plan_name":"Plan A PPO","plan_sponsor_name":"ACME small auto shop","plan_id_type":"ein","plan_id":"1111111111","plan_market_type":"group","last_updated_on":"2020-08-27","version":"2.0.0","provider_references":[{"provider_group_id":1,"network_name":["ACME Choice Provider Group"],"provider_groups":[{"npi":[1111111111,2222222222],"tin":{"type":"ein","value":"11-1111111","business_name":"ACME Provider Group"}}]}],"in_network":[{"negotiation_arrangement":"ffs","name":"Knee Replacement","billing_code_type":"CPT","billing_code_type_version":"2020","billing_code":"27447","description":"Arthroplasty, knee condyle and plateau, medial and lateral compartments","negotiated_rates":[{"provider_references":[1],"negotiated_prices":[{"setting":"inpatient","negotiated_type":"negotiated","negotiated_rate":123.45,"expiration_date":"2022-01-01","service_code":["18","19","11"],"billing_class":"professional","billing_code_modifier":["AS"]}]}]}]}` — [in-network-rates-fee-for-service-single-plan-sample.json](https://github.com/CMSgov/price-transparency-guide/blob/master/examples/in-network-rates/in-network-rates-fee-for-service-single-plan-sample.json)
- **Allowed amounts file (v2.2.1):**
  - Root is the same plan metadata plus `out_of_network[]`.
  - Each `out_of_network` object holds `name`, `billing_code_type`, `billing_code`, `billing_code_type_version`, `description` and `allowed_amounts[]`.
  - Each `allowed_amounts` entry holds `tin`, `service_code[]`, `billing_class` and `payments[]`.
  - Each `payments` entry holds `allowed_amount`, `billing_code_modifier[]` and `providers[{billed_charge, npi[]}]`.
  - Look-back: "the 90-day time period that begins 180 days prior to the publication date."
  — [allowed-amounts README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/allowed-amounts/README.md)
- **Table of Contents (v2.2.1):**
  - `reporting_entity_name`, `reporting_entity_type`, `reporting_structure[{reporting_plans[{plan_name, issuer_name, plan_id_type, plan_id, plan_sponsor_name, plan_market_type}], in_network_files[{description, location}], allowed_amount_file{description, location}}]`, `last_updated_on`, `version`.
  - "Schema 2.0 requires using the Table of Contents file when multiple plans share negotiated rates across In-network files."
  — [table-of-contents README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/table-of-contents/README.md)
- **Version tags and dates:** v1.0.0 through v1.6.2 (v1.6.2 = 2025-06-20); v2.0.0 = 2025-10-01; v2.1.0 = 2026-01-08; v2.2.0 = 2026-02-02; v2.2.1 = 2026-04-07 (VERSION.md = 2.2.1) — [price-transparency-guide tags](https://github.com/CMSgov/price-transparency-guide/tags)
- **v2.0.0 release notes:**
  - "supporting the ability to indicate the setting in which a negotiated rate is based"
  - "restricting provider_group disclosure to only be infile references"
  - "adding new attribute plan_sponsor_name"
  - "Remove provider reference schema. Provider reference files are no longer used. ... Use integer as type for provider_group_id."
  — [v2.0.0 tag commit](https://github.com/CMSgov/price-transparency-guide/releases/tag/v2.0.0)
- **v1.6.2 vs v2.2.1 diff (computed from the schemas):**
  - `negotiated_rates` lost `provider_groups` and now requires `provider_references`.
  - `provider_references` lost the remote `location` URL option.
  - `negotiated_price` requires `setting`.
  - `in_network` gained `severity_of_illness`.
  - The v1.x provider-reference file schema (`{provider_groups[], version}`) existed until v1.6.2.
  — [v1.6.2 provider-reference README](https://github.com/CMSgov/price-transparency-guide/tree/v1.6.2/schemas/provider-reference), [in-network-rates.json @ master](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/in-network-rates.json)
- **v2.1.0 and v2.2.0 changes:**
  - Allowed-amounts files may be empty ("relaxing restrictions for the allow-amount file to remain empty if there is nothing to report"; "removing minLength restriction if the allowed amounts happen to be zero").
  - `plan_id_type` values are lowercase "ein"/"hios".
  - An EIN pattern is enforced.
  - CSTM-00 can no longer be mixed with other POS codes.
  - `"npi":[0]` is allowed.
  — [v2.1.0 commit](https://github.com/CMSgov/price-transparency-guide/commit/f0a7c6b92de24e51eeb633ba03e0e512ada9d8b9), [commit history](https://github.com/CMSgov/price-transparency-guide/commits/master)
- **Schema 2.0 compliance date (search summary):** "all machine-readable files published for March 2026, and the monthly files published thereafter, should be in compliance with schema version 2.0." I did not fetch the page directly — [CMS TiC Technical Clarification](https://www.cms.gov/healthplan-price-transparency/resources/technical-clarification)
- **Proposed rule, CMS-9882-P** (released Dec 19, 2025; published FR Dec 23, 2025; comments due Feb 23, 2026), per search summaries:
  - a change-log file;
  - quarterly cadence;
  - product type, network name and enrollment fields;
  - a root-folder plain-text discovery file with contact info.
  — [CMS fact sheet (proposed)](https://www.cms.gov/newsroom/fact-sheets/transparency-coverage-proposed-rule-cms-9882-p), [Federal Register 2025-23693](https://www.federalregister.gov/documents/2025/12/23/2025-23693/transparency-in-coverage), [Foley](https://www.foley.com/insights/publications/2026/01/proposed-transparency-in-coverage-rules-seek-to-increase-the-usefulness-of-machin/)
- **Final rule, CMS-9882-F** (search summaries; secondary sources):
  - **Publication and effective dates:** published Oct 6, 2026 (FR Doc 2026-20447, 91 FR 63748), effective Dec 7, 2026.
  - **Network-level files:** "one In-network Rate File for each provider network ... rather than for each plan or policy."
  - **Exclusions and taxonomy:** exclusion of "provider-rate combinations ... unlikely to be reimbursed given that provider's specialty", with a new Taxonomy File.
  - **Utilization file:** lists providers actually paid.
  - **Attestation:** accuracy attestations by a named official.
  - **Cadence:** moves from monthly to quarterly.
  - **Text file and footer** requirements.
  - **Change log not confirmed.** Payerset says the final rule "drops two proposed features". I could not confirm whether the change-log file survived.
  - **Phase dates conflict between secondary sources.** Lexology gives taxonomy Sept 6, 2027, text files before Oct 1, 2027, and utilization July 1, 2028. Kutak Rock gives a March 6, 2027 phase for restructured files.
  — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage), [CMS final rule fact sheet](https://www.cms.gov/newsroom/fact-sheets/transparency-coverage-final-rules-cms-9882-f), [Kutak Rock](https://www.kutakrock.com/newspublications/publications/2026/october/new-transparency-in-coverage-rules), [Payerset blog](https://payerset.com/pricetransparencyproject/blog/the-payer-files-get-a-rewrite/), [Lexology](https://www.lexology.com/library/detail.aspx?g=cdd6d993-b260-4035-9d7a-b5e3f77567ea), [Turquoise Health blog](https://turquoise.health/resources/blog/transparency-in-coverage-final-rule-2026-what-changes-for-payer-machine-readable-files)
- **Draft schema v3.0 applicability dates (primary, CMS GitHub, unreleased branch):**
  - Phase 1 (Table of Contents, In-network Rate Files, Allowed Amount Files and their attestations): "April 1, 2027, then quarterly".
  - Phase 2 Taxonomy File: "October 1, 2027, then quarterly".
  - Phase 2 Utilization File: "July 1, 2028, then annually".
  — [develop-v3.0 table-of-contents README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/table-of-contents/README.md)
- **Draft v3.0 In-network Rate File root:**
  - `schema_version` ("3.0.0"), `reporting_entity{name, type}` (type enum: group_health_plan | health_insurance_issuer | third_party_administrator | claims_clearinghouse | other_third_party), `network{network_id, network_name[]}`, `reporting_period{start, end}` (a quarter), `last_updated_on`, `attestation{statements[], attester{name, title, organization?}}`, `related_files{utilization_file, taxonomy_file}`, `provider_references[]`, `service_code_sets[]`, `payment_provisions[]`, `capitation_arrangements[]`, `in_network[]`.
  - `negotiation_arrangement` is now only ffs | bundle; capitation moved to `capitation_arrangements`.
  - Prescription drugs appear only inside bundles.
  - `CSTM-00` is "not accept[ed]" and is replaced by `service_code_set_id`.
  - Allowed billing code types are CPT, HCPCS, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, NDC, HIPPS, LOCAL, EAPG, CDT, RC. Compared with v2.2.1, `ICD` and `CSTM-ALL` are no longer listed. Code ranges are allowed only in capitation `covered_services`.
  - NPIs become 10-digit strings (`["0"]` for TIN-level).
  - The TIN becomes `{ein | npi, business_name}`.
  — [develop-v3.0 in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/in-network-rates/README.md)
- **Draft v3.0 payment provisions:**
  - Each provision has a `provision_type` (outlier | stop_loss | other) and `applies_to` (all_rates | referenced_rates).
  - Its trigger holds a `measure` (billed_charges | estimated_cost | allowed_amount | negotiated_rate | length_of_stay_days) and a `threshold`.
  - Its method holds `negotiated_type`, `rate`, `basis`, `application` (full_amount | amount_above_threshold) and `relation_to_rate` (in_addition_to_rate | in_place_of_rate | greater_of_rate | lesser_of_rate).
  - `cost_to_charge_ratios[]` is optional. Capitation carries a PMPM `rate` with `covered_services` code ranges (`range_start`/`range_end`).
  — [develop-v3.0 in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/in-network-rates/README.md)
- **Draft v3.0 Table of Contents** (now "required"):
  - `networks[{network, negotiated_by{name, arrangement: own|rented|carve_out_vendor|host_plan|plan_sponsor_direct}, in_network_files[], utilization_file, taxonomy_file}]`.
  - `plans[{plan{plan_name, issuer_name, plan_identifier{hios|ein}, plan_market_type, market_segment: individual|small_group|large_group|self_insured, product_type: hmo|ppo|epo|pos|hdhp|indemnity, group_numbers[]}, network_references[]}]`.
  - `allowed_amount_files{individual, small_group, large_group, self_insured}`.
  — [develop-v3.0 table-of-contents README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/table-of-contents/README.md)
- **Draft v3.0 Allowed Amount File:**
  - There is one file per market segment, "aggregated across every plan or policy in that market".
  - `reporting_period` covers "six months of service dates ... beginning nine months before the file is published".
  - An item is included only with "11 or more different claims"; the array may be empty.
  - Each allowed-amount object is grouped by tin, billing_class, a single `service_code`, `setting` (required for institutional) and `billing_code_modifiers`.
  — [develop-v3.0 allowed-amounts README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/allowed-amounts/README.md)
- **Prescription Drug File status:**
  - The master README still says "the Departments have not promulgated any final guidance with respect to the form and manner for the Prescription Drug File."
  - A `v3.0/prescription-drugs` branch (initial commit 2026-11-16) drafts a per-network Rx file with `benefit` (medical | pharmacy), a monthly `reporting_period` and a 90-day `historical_net_price_period`.
  — [price-transparency-guide README](https://github.com/CMSgov/price-transparency-guide/blob/master/README.md), [v3.0/prescription-drugs README](https://github.com/CMSgov/price-transparency-guide/blob/v3.0/prescription-drugs/schemas/prescription-drugs/README.md)
- **Sizes:**
  - "Each payer's MRF dataset is tens to hundreds of terabytes of data and is updated monthly. No monthly deltas are available and individual JSON documents can be over 1TB in size." The same project parsed "an 80GB Anthem in-network-rates fileset" — [danielchalef/mrfparse README](https://github.com/danielchalef/mrfparse)
  - A modern Go streaming parser cites a "208 MB compressed / 3.4 GB uncompressed" example (about 16:1 gzip ratio) processed in about 15 s at about 285 MB RSS — [AccessMRF/tic-mrf-parser](https://github.com/AccessMRF/tic-mrf-parser)
- **TiC guide repo:** 469 stars, last pushed 2026-12-09 (GitHub search API) — [CMSgov/price-transparency-guide](https://github.com/CMSgov/price-transparency-guide)

### Inferences
- The pipeline must support three TiC generations concurrently:
  - **v1.x**, which may still appear in archives: remote provider-reference URLs and inline provider_groups.
  - **v2.x** (current through about Q1 2027): in-file provider_references, CSTM-00, monthly files.
  - **v3.0** (from April 2027): per-network files keyed by `network_id`, quarterly files, payment_provisions, service_code_sets, a required TOC, string NPIs and per-market allowed amounts.
- Design the normalized model around **network_id** and **provider_group** now. v3 makes the network the unit of publication, and the TOC maps plans, including group numbers, to networks. That greatly reduces duplication versus v2's per-plan files.
- The structured `payment_provisions` in v3 (stop-loss and outlier with thresholds) have no HPT equivalent beyond free-text `general_contract_provisions`. An API can expose them as computable rules.
- A single streaming pass with a SIMD JSON parser is necessary. DOM parsing is infeasible for TB-scale files.

### Gaps
- **Total monthly TiC volume.** I found no primary or reliable source quantifying "petabytes per month" across all payers. Only the per-payer "tens to hundreds of TB" claim, from an unmaintained OSS project, was found.
- **Final rule dates.** I could not read the Federal Register final rule text, and secondary sources disagree on phase dates. The CMS draft schema's dates (April 1, 2027; Oct 1, 2027; July 1, 2028) are the most authoritative technical evidence found but are on an unreleased branch.
- I could not confirm whether the change-log file and the root text discovery file survived into the final rule, or the text file's field list. The draft v3.0 READMEs I read do not define a text-file format.

---

## 7. Code systems in these files and their licensing: what a commercial data company must license to display code descriptions

### Takeaway
The two specs use mostly the same code-type vocabulary:
- **HPT v3.0:** CPT, NDC, HCPCS, RC, ICD, DRG, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, LOCAL, EAPG, HIPPS, CDT, CDM, TRIS-DRG, CMG, MS-LTC-DRG.
- **TiC:** largely the same, plus CSTM-ALL.

The licensing burden falls mainly on three code systems when displaying descriptors in a commercial API:
- **CPT:** AMA copyright, requires a distribution license with royalties.
- **Revenue codes:** NUBC/AHA UB-04 manual, requires an AHA license.
- **CDT:** ADA copyright, requires a commercial user license.

**APR-DRG, AP-DRG and EAPG** are 3M/Solventum proprietary. Codes appear in files, but the grouper logic and descriptions are licensed.

**Free or public:** MS-DRG ("free to use without restriction"), HCPCS Level II, ICD-10-PCS ("available for public use"), HIPPS ("no known constraints"), NDC ("no copyright acknowledgment or license requirements"), and LOINC (free, with a mandatory notice).

### Cited Findings
- **Valid HPT v3.0 code types:** CPT, NDC, HCPCS, RC, ICD, DRG, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, LOCAL, EAPG, HIPPS, CDT, CDM, TRIS-DRG, CMG, MS-LTC-DRG. "LOCAL" may be used for internal accounting codes, alone only if no other code type is available — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **CPT copyright and license requirement.**
  - "The AMA holds the copyright in the Current Procedural Terminology (CPT) code set/coding system, and a license is required for use."
  - Required notice: "This material contains content from CPT® Copyright YYYY American Medical Association. All rights reserved. AMA and CPT are registered trademarks of the American Medical Association."
  - Each September, the CPT code set for the following calendar year is released.
  — [HL7 UTG CPT page](https://github.com/HL7/UTG/blob/master/input/pagecontent/CPT.xml), [HL7 UTG ECS_MR-CPT](https://github.com/HL7/UTG/blob/master/input/pagecontent/ECS_MR-CPT.xml)
- **CPT in other IGs:** "CPT is copyrighted by the AMA and as such must be licensed to be used in electronic products or other forms" — [HL7 CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
- **AMA on transparency-rule use:** the AMA says health plans and hospitals may use CPT consumer-friendly descriptors to comply with the plain-language requirement. Its FAQ says CPT use in products "licensed or distributed by a vendor, company or other third party requires a license and royalty payment". The only royalty-free license found is CMS's own, restricted to CMS programs (search summary) — [AMA: CPT descriptors to comply with Transparency Rule](https://www.ama-assn.org/delivering-care/patient-support-advocacy/use-cpt-code-set-comply-hospital-price-transparency-rule), [AMA CPT licensing FAQs](https://www.ama-assn.org/practice-management/cpt/cpt-licensing-frequently-asked-questions-faqs)
- **AMA royalty figures (search summary).** The AMA publishes annual "Standard CPT Distribution Pricing Schedules" (2025, 2026, 2027). The 2026 schedule lists "CPT® Consumer Friendly Data" at "$111.00 per 10,000 unique Consumer Users". The 2025 schedule lists a "Health Plan Model" per-member rate of "$0.00546" for CPT Standard. Internal end-user royalty rates for 2026–2027 are published separately — [AMA 2026 Distribution Pricing Schedule](https://compliance.ama-assn.org/hc/en-us/articles/15166274293399-Notice-Standard-CPT-Distribution-Pricing-Schedule-2026), [AMA 2025 schedule](https://compliance.ama-assn.org/hc/en-us/articles/15253095972247-Notice-Standard-CPT-Distribution-Pricing-Schedule-2025), [AMA 2027 schedule](https://compliance.ama-assn.org/hc/en-us/articles/23915704057751-Notice-Standard-CPT-Distribution-Pricing-Schedule-2027)
- **HCPCS:** "See information on the use of HCPCS Level I (proprietary and owned by American Medical Association) and Level II codes" (CMS HCPCS page). HCPCS Level II comprises "alphanumeric procedure and modifier codes ... A to V range" maintained by CMS — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh), [HL7 UTG HCPCS Level II](https://github.com/HL7/UTG/blob/master/input/pagecontent/ECS_MR-hcpcs-Level-II.xml)
- **Revenue codes (NUBC/AHA):** "These codes are listed within the UB-04 Data Specifications Manual. The Official UB-04 Data Specifications Manual, copyrighted by the American Hospital Association ... the use of codes, descriptions, or any other content contained in the manual to be used in a software application, publication, or any other derivative work must be properly licensed by the AHA ... contact the AHA's licensing manager at 312-422-3366 or ub04@aha.org." — [HL7 UTG AHA NUBC Revenue Codes](https://github.com/HL7/UTG/blob/master/input/pagecontent/ECS_MR-AHANUBCRevenueCodes.xml)
- **CDT (ADA):** "The ADA is the exclusive copyright owner of CDT ... all use, copying or distribution of CDT, or any portion thereof ... in any product or services ... requires a valid commercial user license from the ADA." — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
- **MS-DRG:** "The CMS MS-DRGs are free to use without restriction." — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
- **APR-DRG (3M/Solventum):** "The logic is proprietary to 3M but is available for licensees to view in an online definitions manual" — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
  - Mississippi Medicaid calls APR-DRGs "a proprietary software program ... owned and licensed by Solventum HIS". New versions are released each October 1 (search summary) — [MS Medicaid Grouper Settings](https://medicaid.ms.gov/wp-content/uploads/2025/02/MS-Medicaid-Grouper-Settings-2024-10-04.pdf), [Solventum APR DRG](https://solventum.com/en-us/home/h/f/b5005024009)
  - The TiC guide links EAPG to 3M's patient-classification page — [TiC in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/README.md)
- **NDC:** "NDC codes have no copyright acknowledgment or license requirements." — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
- **ICD-10-PCS:** "was developed for the Centers for Medicare and Medicaid Services (CMS) available for public use." ICD-10-CM's notice says ICD-10 is WHO-copyrighted, with a US adaptation "for U.S. government purposes" — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh)
- **HIPPS:** "CMS maintains HIPPS. There are no known constraints on the use of HIPPS." — [HL7 UTG HIPPS](https://github.com/HL7/UTG/blob/master/input/pagecontent/ECS_MR-HIPPS.xml)
- **LOINC:** "LOINC® is available at no cost under the license at http://loinc.org/license". A notice is required in the copyright element, and some codes carry third-party copyrights — [HL7 UTG LOINC page](https://github.com/HL7/UTG/blob/master/input/pagecontent/LOINC.xml)
- **NCPDP:** NCPDP publications are copyrighted, and permission is limited to Council members ("may not be sold, used or exploited for commercial purposes"). This is relevant because HPT drug-unit values are "based on ... National Council for Prescription Drug Programs" — [CARIN BB CodeSystemStubs.fsh](https://github.com/HL7/carin-bb/blob/master/input/fsh/CodeSystemStubs.fsh), [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **Ongoing litigation:** an American Hospital Association court filing dated 2026-08-24 ("Notice of related case") references a nonprofit transparency group and CPT content. Its claims were not visible in search (search summary) — [Georgetown Litigation Tracker filing](https://litigationtracker.law.georgetown.edu/wp-content/uploads/2025/12/American-Hospital-Association_2026.08.24_DEFENDANTS-NOTICE-OF-RELATED-CASE.pdf)

### Inferences
- **Minimum licensing set** for a commercial API that displays its own code descriptions:
  - an AMA CPT distribution license (royalties scale per user or per member, and consumer-friendly descriptors are priced separately);
  - an AHA/NUBC license for revenue code descriptions;
  - an ADA CDT license if dental is in scope;
  - a 3M/Solventum license for APR-DRG/AP-DRG/EAPG descriptions or grouping logic.
- MS-DRG, HCPCS Level II, ICD-10-PCS/CM, HIPPS, NDC (FDA NDC Directory), APC, CMG and MS-LTC-DRG descriptions can come from CMS/FDA public files. APC, CMG and MS-LTC-DRG are CMS payment-system classifications; that they are free is my inference, as I found no explicit statement.
- **Descriptions already in the files.** Hospital `description` fields and payer `description` fields often quote CPT long descriptors verbatim. Republishing that text commercially is a separate legal question from the regulated entities' own disclosure. Counsel should review whether redistribution of file-sourced CPT text requires an AMA license. The conservative approach is to license CPT, or display codes with the publisher's description while attributing the source file.
- **CDM/LOCAL codes** are hospital-proprietary identifiers with no external license, but also no external meaning. They need mapping via accompanying CPT/HCPCS/RC codes.

### Gaps
- **AMA terms.** I could not read the AMA licensing pages or pricing schedules directly (host not reachable; search budget exhausted), so the exact royalty tables, minimums and whether a "web display" or "data distribution" model applies to a price API are unverified.
- **License costs for NUBC/AHA revenue codes, ADA CDT, and 3M/Solventum APR-DRG/EAPG** were not found.
- **HCPCS Level II public-domain status** is widely understood but was not confirmed from a CMS primary page in this session. The same applies to the FDA NDC Directory's terms.
- I did not determine the AHA-related CPT litigation's subject or status.

---

## 8. Hospital identifiers and reference datasets for linking (CCN, NPI, EIN, Hospital General Information, POS, AHA ID, state license): which are free and which are licensed

### Takeaway
**Identifiers inside the HPT files:**
- **v3.0 files carry Type 2 NPIs** (taxonomy 27/28), the state license number, hospital name, locations and addresses.
- **The EIN** (and optionally an NPI) appears in compliant filenames.

**Free CMS reference data** supply the links:
- the Provider of Services (POS) file, giving CCN, bed count and termination code;
- the Hospital General Information dataset (data.cms.gov `xubh-q36u`);
- the NPPES NPI files.

**TiC files** key providers by TIN (EIN or NPI) plus NPI arrays. They have no CCN.

**AHA IDs** come from the AHA's proprietary survey data and are licensed (no primary source retrieved).

### Cited Findings
- **HPT v3 identifiers:** `type_2_npi` is required: "Include ... Type 2 NPI(s) that are associated with the primary taxonomy code starting with '28' (indicating hospital) or '27' (indicating hospital unit)". `license_number|[state]` carries the state license — [CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/blob/master/Machine-readable%20file/documentation/CSV/README.md)
- **EIN in filenames:** the CMS naming convention embeds the EIN and an optional 10-digit NPI: `<EIN>[-<NPI>]_<name>_standardcharges.csv|json` — [hpt-tool wizard.jsx](https://github.com/CMSgov/hpt-tool/blob/main/src/pages/wizard.jsx)
- **Moqri-Lab sources (free and public):**
  - "CMS Provider of Services, hospital extract, Q3 2026 ... `PGM_TRMNTN_CD` = 00", with bed count (`BED_CNT`).
  - "CMS Hospital General Information, data.cms.gov dataset `xubh-q36u`", which "leaves out rehab, long-term acute care and the 11 cancer hospitals".
  - "Beds are per CCN ... one CCN can cover several campuses."
  - "CMS data is public domain."
  - The catalog's columns include `ccn`, `ein`, `npi`, `npis`, `npi_source`, `ein_990` and `care_compare`.
  — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals), [catalog.csv header](https://github.com/Moqri-Lab/hospitals/blob/main/data/catalog.csv)
- **Other public sources used by an open MRF API project:**
  - NPPES NPI Files (https://download.cms.gov/nppes/NPI_Files.html);
  - the CMS Provider Data Catalog;
  - Medicare FFS Public Provider Enrollment;
  - the NUCC Provider Taxonomy;
  - CMS Marketplace Public Use Files (plan/issuer, HIOS).
  — [EndurantDevs/healthcare-mrf-api README](https://github.com/EndurantDevs/healthcare-mrf-api)
- **TiC provider identity:** v2 `provider_groups[{npi[], tin{type: "ein"|"npi", value, business_name}}]`. Draft v3 uses `tin{ein | npi, business_name}` and `npi` as 10-digit strings, plus Type 2 NPIs in `cost_to_charge_ratios`. Plans are identified by HIOS (5-digit issuer or 10-character product ID) or the sponsor's EIN — [TiC in-network-rates README](https://github.com/CMSgov/price-transparency-guide/blob/master/schemas/in-network-rates/README.md), [develop-v3.0 in-network README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/in-network-rates/README.md), [develop-v3.0 TOC README](https://github.com/CMSgov/price-transparency-guide/blob/develop-v3.0/schemas/table-of-contents/README.md)
- **Website domains:** "No official source lists hospital websites." Projects build domain lists from health-system rules, Wikidata (CC0), OpenStreetMap (ODbL), and the DoltHub/TPAFS link lists (described as CC BY-SA 4.0) — [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)
- **License discrepancy:** TPAFS/transparency-data is marked Apache-2.0 on GitHub (46 stars, last push 2023-11-05) but is described as CC BY-SA 4.0 by a downstream user — [TPAFS/transparency-data](https://github.com/TPAFS/transparency-data); contradicted by [Moqri-Lab/hospitals README](https://github.com/Moqri-Lab/hospitals)

### Inferences
- **Recommended linking spine:**
  1. CCN from POS as the facility master. Keep the CCN-to-campus one-to-many relationship.
  2. Type 2 NPIs from v3 MRFs, joined to NPPES. Use NPPES's "Other Identifiers" and the PECOS/enrollment CCN-to-NPI links to tie MRF to CCN.
  3. EIN from filenames, IRS 990 data or TiC TINs to join hospital MRFs to TiC provider groups.
  4. HIOS and plan IDs from TiC and Marketplace PUFs for plans.
- All of these are free public data. The AHA ID is optional and licensed, so avoid making it a primary key.
- NPPES is an essential bridge, because TiC has only TIN and NPI. The v3 HPT Type 2 NPI requirement makes hospital-to-payer joins far more reliable than v2 name matching.

### Gaps
- The NPPES API endpoints and limits, the NPPES bulk file cadence and size, the exact POS file schema, AHA Annual Survey and AHA ID licensing terms and prices, and state license data availability could not be verified from primary sources in this session. The cms.gov and aha.org hosts were unreachable and the search budget was exhausted.

---

## 9. Open-source tooling that already parses these files: license, activity, stars

### Takeaway
CMS's own CC0 tools (hpt-validator, CLI, hpt-tool) and Apache-2.0 TiC validator are the most maintained. Community TiC parsers include:
- DoltHub's `mrfutils` (Python/ijson; Apache-2.0; inactive since 2023);
- `mrfparse` (Go/simdjson; Apache-2.0; unmaintained);
- newer 2026 projects such as AccessMRF `tic-mrf-parser` (Go to Parquet, MIT) and `hpt-parser-rs` (Rust, CC0, handles HPT 2.0–3.0 tall, wide and JSON).

Turquoise Health and Serif Health have not open-sourced production parsers. Turquoise's public repos include an early (2021) suggested provider file format.

### Cited Findings
- **CMS tools.** Stars as of 2026-12-13 via the GitHub search API:

  | Repo | Language | License | Stars | Last push |
  |---|---|---|---|---|
  | CMSgov/hpt-validator | TypeScript | CC0 | 5 | 2026-12-03 |
  | CMSgov/hpt-validator-cli | TypeScript | CC0 | 10 | 2026-11-05 |
  | CMSgov/hpt-tool | JS | CC0 | 20 | 2026-11-20 |
  | CMSgov/price-transparency-guide-validator | C++/TS | Apache-2.0 | 44 | 2026-05-15 |
  | CMSgov/price-transparency-guide (schemas) | — | — | 469 | 2026-12-09 |

  - GitHub's license detector shows "NOASSERTION" for the three HPT tools, but each LICENSE.md states public domain in the US plus a worldwide CC0 1.0 waiver, and each package.json says `CC0-1.0`.
  — [hpt-validator](https://github.com/CMSgov/hpt-validator), [hpt-validator-cli](https://github.com/CMSgov/hpt-validator-cli), [hpt-tool LICENSE.md](https://github.com/CMSgov/hpt-tool/blob/main/LICENSE.md), [price-transparency-guide-validator](https://github.com/CMSgov/price-transparency-guide-validator), [price-transparency-guide](https://github.com/CMSgov/price-transparency-guide)
- **DoltHub mrfutils:**
  - "a python package to help filter and flatten the enormous MRF files." It pre-filters `negotiated_type in ["negotiated", "fee schedule"]`, keeps a `file_rate` bookkeeping table, ignores files whose `last_updated_on` is not at the top, and recommends the `yajl` backend for `ijson`.
  - Repo dolthub/data-analysis: Apache-2.0, 52 stars, last push 2023-07-12.
  - A Rust port exists (oldlrhoads/mrfutils-rs, 1 star, 2023).
  — [mrfutils README](https://github.com/dolthub/data-analysis/tree/main/transparency-in-coverage/python/mrfutils), [oldlrhoads/mrfutils-rs](https://github.com/oldlrhoads/mrfutils-rs)
- **DoltHub's JSON splitter:** dolthub/jsplit is "A Go program to split large JSON files into many jsonl files" (Apache-2.0, 63 stars, last push 2022-12-21) — [dolthub/jsplit](https://github.com/dolthub/jsplit)
- **mrfparse:**
  - "This repo is no longer maintained".
  - Built on `simdjson-go` (requires AVX2/CLMUL; ARM is slow); outputs Parquet; reads HTTP, S3 and GCS; filters by CPT/HCPCS list.
  - Benchmark: under 5 minutes for 500 shoppable services from an 80 GB Anthem fileset on 12 cores with 6 GB RAM.
  - Apache-2.0, 23 stars, last push 2024-11-19.
  — [danielchalef/mrfparse](https://github.com/danielchalef/mrfparse)
- **AccessMRF tic-mrf-parser:**
  - Streams gzip TiC in-network JSON from a URL into `in_network.parquet.zstd` (one row per negotiated price), `provider_references.parquet.zstd` and `metadata.json`, in a single pass with no disk staging.
  - MIT, Go 1.24+, created 2026-08-28, 1 star.
  — [AccessMRF/tic-mrf-parser](https://github.com/AccessMRF/tic-mrf-parser)
- **hpt-parser-rs:**
  - "A streaming parser for CMS Hospital Price Transparency machine-readable files ... reads CSV files (tall and wide) and JSON files of data dictionary versions 2.0.0 to 3.0.0 ... one record per charge item and payer/plan." It is lenient, "does not validate", and is configured via TOML columns.
  - Performance: 2.5 GB wide CSV in 4.5 s with 62 MB RSS.
  - CC0, created 2026-10-22, 1 star.
  — [digitalashes/hpt-parser-rs](https://github.com/digitalashes/hpt-parser-rs)
- **nathansutton/hospital-price-transparency:** a "Self-healing scraper ... from 5,000+ hospitals" using git-scraping to archive price history. GitHub marks it Apache-2.0 while its README badge says MIT. 17 stars, last push 2026-01-29 — [nathansutton/hospital-price-transparency](https://github.com/nathansutton/hospital-price-transparency)
- **TPAFS (Persius)/transparency-data:** curated hospital MRF URL lists (`machine_readable_links.csv`) and insurer TiC landing pages. 46 stars, last push 2023-11-05 — [TPAFS/transparency-data](https://github.com/TPAFS/transparency-data)
- **Moqri-Lab/hospitals:** a cms-hpt.txt crawler and catalog with weekly GitHub Action discovery. MIT, created 2026-11 — [Moqri-Lab/hospitals](https://github.com/Moqri-Lab/hospitals)
- **EndurantDevs/healthcare-mrf-api:** an "open data-ingestion and API platform for public U.S. healthcare pricing, provider, plan, pharmacy" data, combining TiC MRF indexes, NPPES, Marketplace PUFs and more. Python, 10 stars, actively pushed (2026-12-13), license NOASSERTION — [EndurantDevs/healthcare-mrf-api](https://github.com/EndurantDevs/healthcare-mrf-api)
- **Turquoise Health:** public repos include `provider-price-transparency-guide` ("A suggested file format for machine-readable files published by healthcare providers to meet 45 CFR 180", 2021, 6 stars) and `pricepoints` (MIT, R). No production MRF parser was found — [turquoisehealth/provider-price-transparency-guide](https://github.com/turquoisehealth/provider-price-transparency-guide), [turquoisehealth GitHub search](https://github.com/turquoisehealth)
- **Serif Health:** public repos are `gfe_demo` and `takehome` (MIT). No MRF parser was found — [serif-health GitHub](https://github.com/serif-health)
- **Payerset:** public repos include `parquet-editor` (MIT, DuckDB GUI) and docs. No parser was found — [Payerset GitHub](https://github.com/Payerset)
- **File-size analysis:** alecstein/transparency-in-coverage-filesizes (44 stars, 2022) is a DoltHub-era repo for analyzing TiC file sizes — [alecstein/transparency-in-coverage-filesizes](https://github.com/alecstein/transparency-in-coverage-filesizes)

### Inferences
- **No dominant, maintained OSS TiC parser exists for schema v2.x or the upcoming v3.0.** Most mature community tools predate the October 2025 v2.0 change, which removed remote provider references and made `setting` required. They will need updates, so plan to build in-house:
  - a SIMD/streaming JSON stage (Go simdjson, Rust serde/simd-json, or the ijson+yajl pattern);
  - Parquet output partitioned by payer, network, billing code and month or quarter.
- **For HPT**, the CMS validator (CC0) plus a lenient streaming parser like `hpt-parser-rs` (CC0) is a reasonable foundation, with no license friction.
- Archive-style projects (nathansutton, Moqri, TPAFS) are useful seed lists for discovery. Check their data licenses (Apache, MIT, possibly CC BY-SA) before commercial reuse.

### Gaps
- I could not review engineering blog posts from Turquoise, Serif, Payerset, DoltHub or Gigasheet. Their sites are not on GitHub, and the search budget was exhausted. Performance figures above are limited to what the repos themselves state.
