# US Healthcare Price Transparency: Regulations and Enforcement (as of December 13, 2026)

Research method notes for the report writer:
- WebFetch could not reach cms.gov or hklaw.com from this session (host not in the network allowlist), and federalregister.gov / ecfr.gov were also blocked from the shell. Most findings therefore come from WebSearch result summaries (extended mode) of the cited pages, plus **primary text read directly from CMS's official GitHub repositories** (raw.githubusercontent.com was reachable): the CMS Hospital Price Transparency v3.0 CSV data dictionary and the Transparency in Coverage schema repo.
- The session's shared WebSearch budget ran out before every thread was closed (notably: AEOB status in late 2026, the House floor status of H.R. 9393, and several state statutes). Those are listed under Gaps.
- Items marked **[background, not re-verified this session]** are well-established regulatory facts from the researcher's prior knowledge. They point to the governing regulation or rule, but the page was not re-read in this session. Treat them as high-confidence but unverified.
- Labels: **HISTORICAL** = superseded or past; **CURRENT** = in force December 2026; **PROPOSED/PENDING** = not final; **FUTURE** = final but not yet applicable.

## 1. Hospital Price Transparency (HPT) rule, 45 CFR Part 180: original requirements (effective January 1, 2021)

### Takeaway
Starting January 1, 2021, every US hospital (with narrow exceptions) has had to publish (1) one machine-readable file (MRF) with five types of "standard charges" for all items and services and (2) a consumer-friendly display of 300 shoppable services, or a price estimator tool instead. The rule was upheld in court in 2020, and it is the legal base for all later changes.

### Cited Findings
- **Legal basis and scope (CURRENT):** The requirements are codified at 45 CFR Part 180. They apply to facilities that meet the definition of "hospital" at 45 CFR §180.20 and are not excepted under §180.30(b). Hospitals must publish standard charges in two ways: "a machine-readable file containing a list of all standard charges for all items and services as provided in §180.50" and "a consumer-friendly list of standard charges for a limited set of shoppable services as provided in §180.60." — [CMS HPT GitHub README](https://github.com/CMSgov/hospital-price-transparency)
- **Originating rule (HISTORICAL):** The CY2020 OPPS/ASC final rule CMS-1717-F2, "Price Transparency Requirements for Hospitals to Make Standard Charges Public," was published November 27, 2019 (84 FR 65524), effective January 1, 2021 — [CMS-1717-F2 (HHS copy)](https://www.hhs.gov/sites/default/files/cms-1717-f2.pdf); [PORH summary: effective date pushed to 2021](https://www.porh.psu.edu/cms-issues-final-rule-on-hospital-price-transparency-pushes-effective-date-to-2021/) [FR citation is background, not re-verified this session]
- **The five standard charge types, as CMS currently defines them (CURRENT):**
  - Gross charge: "the charge for an individual item or service that is reflected on a hospital's chargemaster, absent any discounts."
  - Discounted cash price: "the charge that applies to an individual who pays cash (or cash equivalent)."
  - Payer-specific negotiated charge: encoded as a dollar amount, a percentage, or an algorithm, by payer name and plan name.
  - De-identified minimum negotiated charge: "the lowest charge that a hospital has negotiated with all third party payers for an item or service."
  - De-identified maximum negotiated charge: the highest such charge.
  — [CMS HPT CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- **Consumer-friendly display (CURRENT, original design):** 300 shoppable services, of which 70 are CMS-specified (or as many of the 70 as the hospital provides) and the rest hospital-selected. A hospital that offers an internet-based price estimator tool meeting the rule's criteria is deemed to satisfy the shoppable-services requirement. — [45 CFR Part 180 (eCFR)](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-E/part-180) [background, not re-verified this session]
- **Update frequency (CURRENT):** Hospitals must release the MRF and update it at least annually — [Peterson-KFF Health System Tracker](https://www.healthsystemtracker.org/brief/first-look-at-new-hospital-price-transparency-provisions-some-factors-complicate-price-comparisons/)
- **Access conditions (CURRENT):** The regulation requires the MRF to be available "to automated searches and direct file downloads through a link posted on a publicly available website." It must also be free of charge and available without an account, password or personal information [the last three are background, not re-verified this session] — [45 CFR Part 180 (eCFR)](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-E/part-180), as quoted in search results
- **Original penalty (HISTORICAL):** At most $300 per day per hospital until the CY2022 rule raised it. — [CMS Nov 2, 2021 press release on CY2022 OPPS final rule](https://cms.gov/newsroom/press-releases/cms-oppsasc-final-rule-increases-price-transparency-patient-safety-and-access-quality-care) [the $300 figure is background; the press release announced the increase]
- **Litigation (HISTORICAL, settled):** In *American Hospital Ass'n v. Azar*, No. 20-5193, 983 F.3d 528, decided December 29, 2020, the D.C. Circuit affirmed the district court's June 2020 ruling for HHS. It held that the rule does not violate the ACA, the APA, or the First Amendment, because it compels only "factual and uncontroversial" information — [D.C. Cir. opinion](https://media.cadc.uscourts.gov/opinions/docs/2020/12/20-5193-1877500.pdf); [Justia](https://law.justia.com/cases/federal/appellate-courts/cadc/20-5193/20-5193-2020-12-29.html); [Georgetown litigation tracker](https://litigationtracker.law.georgetown.edu/litigation/american-hospital-association-et-al-v-azar/)
- In the search results reviewed, I found no record of en banc rehearing or Supreme Court review. The AHA said in December 2020 that it was "considering" rehearing — [Georgetown litigation tracker](https://litigationtracker.law.georgetown.edu/litigation/american-hospital-association-et-al-v-azar/)

### Inferences
- Disclosing negotiated rates has been judicially settled since December 2020. The legal risk to the underlying data stream comes from changes to rules and statutes, not from courts.
- The MRF must be updated only "at least annually," so a hospital's posted prices can legally be up to about a year old. An API should expose `last_updated_on` and flag staleness.

### Gaps
- I did not re-read the CY2020 rule text for the exact price-estimator-tool criteria. ecfr.gov and federalregister.gov were blocked.

## 2. CY2022 and CY2024 OPPS changes (penalties, access barriers, template, data elements, txt/footer, attestation, enforcement)

### Takeaway
CY2022 (effective January 1, 2022) made penalties scale with bed count, up to about $2M per hospital per year, and banned barriers to automated MRF access. CY2024 (published November 2023) required the CMS template by July 1, 2024, more data elements by January 1, 2025, a root-level `cms-hpt.txt` file and a "Price Transparency" footer link from January 1, 2024, an accuracy affirmation, and new enforcement tools.

### Cited Findings
- **CY2022 penalty schedule (CURRENT, effective January 1, 2022):** Under 45 CFR 180.90 the maximum daily CMP is $300 for hospitals with 30 or fewer beds, $10 × beds for 31–550 beds, and $5,500 for more than 550 beds — [Cleverley + Associates](https://www.cleverleyassociates.com/blog/cy26-opps-final-rule-hospital-price-transparency-change/); [NAHRI](https://nahri.org/articles/cms-begin-enforcing-new-price-transparency-requirements-april-1); [CMS press release, Nov 2, 2021](https://cms.gov/newsroom/press-releases/cms-oppsasc-final-rule-increases-price-transparency-patient-safety-and-access-quality-care). The yearly maximum works out to $5,500 × 365 = $2,007,500 for the largest hospitals (arithmetic). HHS's June 2026 announcements described possible fines "up to $2 million" — [Fierce Healthcare](https://www.fiercehealthcare.com/providers/hundreds-hospitals-warned-over-price-transparency-failings-ap-reports); [Just the News](https://justthenews.com/politics-policy/health/hhs-warns-500-hospitals-comply-price-transparency-rules)
- **CY2022 ban on access barriers (CURRENT, effective January 1, 2022):** A Florida Hospital Association FAQ that reproduces CMS FAQs says the MRF must be accessible to automated searches and direct downloads via a public link. It names "blocking codes" and CAPTCHA as examples of prohibited barriers to automated searches — [FHA-hosted CMS HPT FAQ (updated Nov 29, 2022)](https://thefga.org/wp-content/uploads/2023/06/hospital-price-transparency-frequently-asked-questions_Updated_11.29.22.pdf); [Turquoise Health on CY2022 rule](https://turquoise.health/resources/blog/cy-2022-transparency-final-rule-increased-penalties-for-non-compliant-hospitals)
- **CY2024 OPPS final rule (HISTORICAL phase-in, now CURRENT):** Compliance deadlines ran from January 1, 2024 to January 1, 2025. The drug unit and drug type of measurement elements took effect January 1, 2025. CMS updated its FAQs ahead of the July 1, 2024 compliance date for the template — [JD Supra: CMS updates HPT FAQs after CY2024 rule](https://www.jdsupra.com/legalnews/cms-updates-hospital-price-transparency-6668592/); [America's Essential Hospitals](https://essentialhospitals.org/cms-issues-cy-2024-opps-final-rule/); [Holland & Knight CY2024 summary](https://www.hklaw.com/en/insights/publications/2023/11/cms-releases-cy-2024-opps-and-asc-final-rule)
- **CMS template (CURRENT):** Since July 1, 2024 the MRF must follow a CMS template (CSV "wide," CSV "tall," or JSON schema) with its data dictionary — [NAHRI: CY2024 final rule](https://nahri.org/articles/2024-opps-final-rule-significant-updates-hospital-price-transparency-regulations-approved); [Spreadrun guide](https://www.spreadrun.com/guides/hospital-price-transparency-file-requirements-2026)
- **`cms-hpt.txt` and footer link (CURRENT, effective January 1, 2024):** 45 CFR 180.50(d)(6) requires a .txt file in the root folder of the website hosting the MRF. CMS describes its TXT Generator as helping hospitals create "the required cms-hpt.txt file, which supports automated searches for MRFs." Hospitals must also put a footer link labeled "Price Transparency" on their homepage — [Spreadrun guide](https://www.spreadrun.com/guides/hospital-price-transparency-file-requirements-2026); [Crowell CY2024 alert](https://www.crowell.com/en/insights/client-alerts/cms-finalizes-cy-2024-outpatient-prospective-payment-and-ambulatory-surgical-center-payment-systems-rule); [CMS HPT tools: TXT File Generator, File Naming Wizard, Validator](https://cmsgov.github.io/hpt-tool/)
- **Affirmation (HISTORICAL form; replaced by the CY2026 attestation):** CY2024 required hospitals to affirm that, to the best of their knowledge and belief, the file includes all applicable standard charge information and is accurate — [Crowell](https://www.crowell.com/en/insights/client-alerts/cms-finalizes-cy-2024-outpatient-prospective-payment-and-ambulatory-surgical-center-payment-systems-rule)
- **CY2024 enforcement changes (CURRENT):** Hospitals must submit an acknowledgement that they received a CMS warning notice. CMS finalized broader updates to how it assesses, monitors and enforces compliance, including working with health-system leadership and publicizing more about enforcement actions — [Crowell](https://www.crowell.com/en/insights/client-alerts/cms-finalizes-cy-2024-outpatient-prospective-payment-and-ambulatory-surgical-center-payment-systems-rule); [JD Supra](https://www.jdsupra.com/legalnews/cms-updates-hospital-price-transparency-6668592/) [health-system and publicizing details are partly background]
- **"Estimated allowed amount" (HISTORICAL):** CY2024 required this element (from January 1, 2025) for payer-specific charges based on percentages or algorithms. The CY2026 rule replaced it (see Section 3). Hospitals had widely used a "999999999" placeholder when historic data were thin. CMS's May 22, 2025 guidance ended that practice and told hospitals to encode an actual dollar figure, based on a 12-month average where possible — [AHA News, May 22, 2025](https://www.aha.org/news/headline/2025-05-22-cms-releases-new-guidance-rfis-hospital-and-insurer-price-transparency); [Stevens & Lee](https://www.stevenslee.com/health-law-observer-blog/cms-issues-updated-hospital-price-transparency-guidance-and-related-rfi/)

### Inferences
- `cms-hpt.txt` plus the footer link give a crawler a standard way to find hospital MRFs: fetch `/cms-hpt.txt` at the hospital domain root, then follow `mrf-url`. The field name `mrf-url` is background knowledge of the CMS TXT generator format and was not re-verified this session.
- MRFs posted before July 2024 used no standard layout. Files posted before 2025 lack drug units and modifiers, and files posted between 2025 and early 2026 may contain "999999999" or estimated values. Historical backfills need version-aware parsers.

### Gaps
- I could not open the CY2024 Federal Register text (88 FR 81540, November 22, 2023, a background citation) to confirm every enforcement provision word for word.
- The exact field list inside `cms-hpt.txt` (location-name, source-page-url, mrf-url, contact-name, contact-email) is background knowledge, not verified this session.

## 3. CY2026 OPPS final rule (CURRENT) and CY2027 OPPS rule (no new HPT requirements)

### Takeaway
The CY2026 OPPS/ASC final rule (CMS-1834-FC; released November 21, 2025; published in the Federal Register November 25, 2025, FR Doc. 2025-20907) took effect January 1, 2026, with enforcement from April 1, 2026. It replaced the "estimated allowed amount" with remittance-based median, 10th and 90th percentile allowed amounts and a count. It added Type 2 NPIs, a mandatory attestation naming a CEO or senior official, CMS template v3.0, and a 35% penalty reduction for hospitals that waive an ALJ hearing. The CY2027 rule (proposed July 2, 2026, CMS-1850-P; finalized November 2026) contained only an RFI on price transparency and finalized no new HPT policy.

### Cited Findings
- **Dates:** The CY2026 rule was issued November 21, 2025 as CMS-1834-FC and published November 25, 2025 (FR Doc. 2025-20907). The changes took effect January 1, 2026, with CMS enforcement beginning April 1, 2026 — [Federal Register 2025-20907](https://www.federalregister.gov/documents/2025/11/25/2025-20907/medicare-program-hospital-outpatient-prospective-payment-and-ambulatory-surgical-center-payment); [CMS fact sheet, Nov 21, 2025](https://www.cms.gov/newsroom/fact-sheets/cy-2026-opps-ambulatory-surgical-center-final-rule-hospital-price-transparency-policy-changes); [CMS v3.0 CSV data dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV) ("effective January 1, 2026, with CMS enforcement beginning April 1, 2026")
- **Allowed amounts (primary text from the CMS v3.0 data dictionary):**
  - The new elements are Median Allowed Amount, 10th Percentile Allowed Amount, 90th Percentile Allowed Amount, and Count of Allowed Amounts, each reported per payer and plan.
  - They are required only when the payer-specific negotiated charge is encoded as a percentage or algorithm: "If the payer-specific negotiated charge is based on a percentage or algorithm, the MRF must include the 'Median Allowed Amount', '10th Percentile Allowed Amount', and '90th Percentile Allowed Amount' elements."
  - Lookback: "a time period no less than 12 months and no longer than 15 months prior to posting the machine-readable file."
  - Data source: "Hospitals must use EDI 835 ERA transaction data or an alternative equivalent source of remittance data."
  - Calculation: the total allowed amount is "derived from the gross charge minus contractual adjustments and consists of the portion billed to a payer… and the portion, if any, billed to the patient." Hospitals exclude $0 remittances. For an even count, take "the next highest observed value."
  - Count valid values: "0", "1 through 10", or a whole number of 11 or more with no thousands separator. If the count is "0," the percentiles are not encoded and an explanation is required in the notes.
  — [CMS HPT CSV Data Dictionary v3.0](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- **Type 2 NPI:** The file must list Type 2 NPIs "associated with the primary taxonomy code starting with '28' (indicating hospital) or '27' (indicating hospital unit) and that is active as of the date of the most recent update." Multiple NPIs are pipe-delimited. — [CMS v3.0 data dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV); [CMS fact sheet](https://www.cms.gov/newsroom/fact-sheets/cy-2026-opps-ambulatory-surgical-center-final-rule-hospital-price-transparency-policy-changes)
- **Attestation and senior official:**
  - New required header fields are `attester_name`, defined as "the first and last name of the hospital chief executive officer, president, or senior official designated to oversee the encoding of true, accurate, and complete data in the MRF," and a CMS-defined Attestation Statement whose value must be `true` (45 CFR 180.50(a)(3)).
  - The statement says, in part: "This hospital has included all payer-specific negotiated charges in dollars that can be expressed as a dollar amount. For payer-specific negotiated charges that cannot be expressed as a dollar amount… the hospital attests that the payer-specific negotiated charge is based on a contractual algorithm, percentage or formula… and has provided all necessary information… for the public to be able to derive the dollar amount."
  — [CMS v3.0 data dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- **Other v3.0 header fields (CURRENT):** hospital_name (legal business name), last_updated_on (ISO 8601), version, location_name, hospital_address (required at minimum for all inpatient facilities and stand-alone EDs), type_2_npi, license_number|[state], attester_name, and the attestation statement — [CMS v3.0 data dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- **Item-level fields (CURRENT v3.0):**
  - description; code|i and code|i|type
  - drug_unit_of_measurement and drug_type_of_measurement (NDC/NCPDP based)
  - gross; discounted_cash; payer_name; plan_name; modifiers
  - negotiated_dollar, negotiated_percentage, negotiated_algorithm
  - median_amount, 10th_percentile, 90th_percentile, count
  - min, max; methodology; additional_generic_notes / additional_payer_notes
  - Methodology enum: `case rate`, `fee schedule`, `percent of total billed charges`, `per diem`, `other`.
  - Code-type enum: CPT, NDC, HCPCS, RC, ICD, DRG, MS-DRG, R-DRG, S-DRG, APS-DRG, AP-DRG, APR-DRG, APC, LOCAL, EAPG, HIPPS, CDT, CDM, TRIS-DRG, CMG, MS-LTC-DRG.
  - Optional fields: financial_aid_policy, general_contract_provisions (stop-loss, carve-outs, outliers), billing_class.
  - Numeric fields must be positive. "N/A"-style placeholders are prohibited.
  — [CMS v3.0 data dictionary](https://github.com/CMSgov/hospital-price-transparency/tree/master/Machine-readable%20file/documentation/CSV)
- **Template v3.0.0 (CURRENT):** CSV tall and wide templates are named `V3.0.0_Tall_CSV_Format_Template.csv` and `V3.0.0_Wide_CSV_Format_Template.csv`, alongside a JSON schema. CMS hosts an online MRF validator — [CMS HPT GitHub README](https://github.com/CMSgov/hospital-price-transparency); [Health Law Center: updates due by April 1, 2026](https://healthlawcenter.com/key-price-transparency-updates-hospitals-must-comply-with-by-april-1-2026/)
- **35% CMP reduction (CURRENT from January 1, 2026):** CMS may cut a CMP by 35% if the hospital waives its right to an ALJ hearing within 30 days. The reduction is not available to hospitals that failed to post an MRF at all or failed to provide the shoppable-services consumer display. CMS did not finalize new conditions for imposing CMPs — [Cleverley + Associates](https://www.cleverleyassociates.com/blog/cy26-opps-final-rule-hospital-price-transparency-change/); [NAHRI](https://nahri.org/articles/cms-begin-enforcing-new-price-transparency-requirements-april-1); [CMS MLN7215754, March 2026](https://www.cms.gov/files/document/mln7215754-hospital-price-transparency.pdf)
- **Turquoise Health and McDermott+ analyses of the CY2026 final rule** — [Turquoise Health](https://turquoise.health/resources/blog/unpacking-the-specifics-of-the-cy-2026-final-rule); [McDermott+](https://www.mcdermottplus.com/blog/regs-eggs/the-wait-is-over-the-cy-2026-opps-final-rule-is-finally-here/); [CMS webinar slides on CY2026 HPT final rule](https://www.cms.gov/files/document/webinar-hospital-price-transparency-cy2026-opps-asc-final-rule-slides.pdf)
- **Voluntary consumer-friendly display template (CURRENT, November 2026):** On or about November 24, 2026, CMS released a voluntary "shoppable services sample file" with an example file, data dictionary and Consumer User Guide for the §180.60 display. CMS states its use is optional, but hospitals that use it "must include all data elements required by 45 CFR § 180.60(b)" — [AHA News, Nov 24, 2026](https://www.aha.org/news/headline/2026-11-24-cms-releases-shoppable-services-sample-file-other-resources-assist-hospital-price-transparency); [CMS HPT GitHub README](https://github.com/CMSgov/hospital-price-transparency)
- **CY2027 OPPS proposed rule (CMS-1850-P, released July 2, 2026):** It included a price transparency RFI but no proposed regulatory change. The RFI asked how to "strengthen MRF requirements," increase standardization, improve "accuracy and completeness of reporting within free text fields," how hospitals disclose contract terms, and how comparable and useful the consumer-friendly display is — [Holland & Knight, July 2026](https://www.hklaw.com/en/insights/publications/2026/07/cms-issues-sweeping-cy-2027-hospital-opps); [Lexology](https://www.lexology.com/library/detail.aspx?g=969644d3-62b7-4234-902b-a8f08a81cd26); [BPC explainer](https://bipartisanpolicy.org/explainer/medicare-2027-hospital-outpatient-proposed-rule/); [Federal Register public inspection 2026-13656](https://public-inspection.federalregister.gov/2026-13656.pdf)
- **CY2027 OPPS final rule (November 2026):** "CMS did not finalize any new policies in response to RFIs regarding hospital price transparency… but may consider comments received in future rulemaking." The final OPPS update was 2.3% (proposed 2.4%) — [Holland & Knight, Nov 2026](https://www.hklaw.com/en/insights/publications/2026/11/cms-issues-sweeping-cy-2027-hospital-opps-asc-final-rule)
- **Related CMS initiative:** Late in 2025 CMS began looking into hospital cost-to-charge ratios, outlier payments and chargemasters, according to a Missouri Hospital Association summary of the CY2026 final rule — [MHA summary](https://mhanet.imgix.net/fs_public/11-24-2025-Final-FY-2026-OPPS.pdf?dl=)

### Inferences
- **2026 HPT rules on the ground:** CY2026's rules are what is in force now and through at least CY2027. Because CY2027 added nothing, the next window for a regulatory change is the CY2028 OPPS proposed rule (normally about July 2027, effective January 2028 at the earliest). The RFI topics (free-text standardization, contract terms) signal what may come.
- **Percentiles are not universal:** Percentile allowed amounts appear only for percentage- or algorithm-based contract lines, not every line. Dollar-amount lines carry only the negotiated dollar figure. Small-volume lines show "1 through 10" without an exact count.
- **Normalization is still needed:** Free-text algorithm fields remain the hardest normalization problem, which CMS itself acknowledged in the CY2027 RFI.
- **Type 2 NPI as a join key:** Type 2 NPIs (taxonomy 27/28) give a clean key to NPPES and to TiC payer files, whose provider_references contain NPI and TIN. This is a major improvement for building a unified hospital/payer price index.
- **Attestation and accountability:** A named attester creates personal accountability, which may improve data completeness after April 2026.

### Gaps
- I did not find the exact release date or Federal Register citation of the CY2027 OPPS final rule. Holland & Knight dates its summary November 2026.
- I could not read the CMS fact sheets directly (cms.gov blocked). The CY2026 details rest on the CMS GitHub data dictionary, which is primary, plus secondary summaries.
- I did not verify whether the CY2026 rule changed the price estimator tool or the consumer-friendly display.

## 4. Executive Order 14221 (February 25, 2025) and later executive actions

### Takeaway
EO 14221 told HHS, DOL and Treasury to require "actual prices, not estimates," to make pricing data standardized and comparable, and to strengthen enforcement within 90 days. It led to the May 22, 2025 guidance and RFIs, the CY2026 HPT rule, TiC schema 2.0, the TiC proposed rule (December 2025) and final rule (October 2026), and a hard enforcement turn in spring 2026. The January 2026 "Great Healthcare Plan" asked Congress to write transparency into statute.

### Cited Findings
- EO 14221, "Making America Healthy Again by Empowering Patients with Clear, Accurate, and Actionable Healthcare Pricing Information," was signed February 25, 2025. Section 3 directs the Secretaries of the Treasury, Labor and HHS, within 90 days, to require disclosure of "actual prices, not estimates," to issue guidance or proposed rules making pricing information standardized and easy to compare across hospitals and plans, and to update enforcement policies — [Wikisource text](https://en.wikisource.org/wiki/Executive_Order_14221); [Federal Register public inspection 2025-03440](https://public-inspection.federalregister.gov/2025-03440.pdf); [govinfo](https://www.govinfo.gov/link/cpd/executiveorder/14221)
- **May 22, 2025 tri-agency package:**
  - (a) A DOL/HHS/Treasury RFI on the TiC prescription drug MRF, published in the Federal Register June 2, 2025.
  - (b) Updated CMS HPT guidance that pushed actual prices over estimates and dropped the "999999999" placeholder.
  - (c) A CMS RFI on HPT accuracy, completeness, compliance and enforcement, with comments due July 21, 2025.
  - (d) A commitment to update the TiC schema.
  — [DOL news release, May 22, 2025](https://www.dol.gov/newsroom/releases/ebsa/ebsa20250522); [FR: Rx MRF RFI, June 2, 2025](https://www.federalregister.gov/documents/2025/06/02/2025-09858/request-for-information-regarding-the-prescription-drug-machine-readable-file-requirement-in-the); [AHA News](https://www.aha.org/news/headline/2025-05-22-cms-releases-new-guidance-rfis-hospital-and-insurer-price-transparency); [NatLawReview](https://natlawreview.com/article/cms-issues-request-public-input-hospital-pricing-transparency); [Georgetown CHIR](https://chir.georgetown.edu/federal-officials-announce-steps-to-strengthen-health-care-price-transparency/)
- **Downstream rules:** The CY2026 OPPS HPT changes (November 2025), the TiC proposed rule (December 23, 2025) and the TiC final rule (October 6, 2026) all cite EO 14221. The October 2026 TiC final rule references both EO 13877 (2019) and EO 14221 — [govinfo FR 2025-12-23 (2025-23693)](https://www.govinfo.gov/content/pkg/FR-2025-12-23/pdf/2025-23693.pdf); [govinfo FR 2026-10-06 (2026-20447)](https://www.govinfo.gov/content/pkg/FR-2026-10-06/pdf/2026-20447.pdf)
- **"Great Healthcare Plan" (January 15, 2026):** This is a White House legislative proposal. It would require providers and insurers that accept Medicare or Medicaid to post prices where they do business and would create a "Plain English Insurance Standard." It needs Congress to act, and I found no evidence it has been enacted — [The Fiscal Times](https://www.thefiscaltimes.com/2026/01/15/Trump-Unveils-Great-Healthcare-Plan-Few-Specifics); [Advisory Board](https://www.advisory.com/daily-briefing/2026/01/16/trump-healthcare-plan); [Medical Economics](https://www.medicaleconomics.com/view/president-trump-s-great-healthcare-plan-here-s-what-to-know-now); [House Ways & Means](https://waysandmeans.house.gov/2026/01/16/chairman-smith-a-great-health-care-plan-for-patients-not-special-interests)
- **June 9, 2026 enforcement announcement:** HHS/CMS said 519 hospitals in every state except Alaska received noncompliance letters (warning notices or CAP requests) between April and early June 2026. HHS Secretary Kennedy called them a formal notice and said the "grace period has ended" — [Fierce Healthcare](https://www.fiercehealthcare.com/providers/hundreds-hospitals-warned-over-price-transparency-failings-ap-reports); [Becker's](https://www.beckershospitalreview.com/finance/hospitals-received-price-transparency-warnings-but-few-penalties-in-2026/); [Just the News](https://justthenews.com/politics-policy/health/hhs-warns-500-hospitals-comply-price-transparency-rules)

### Inferences
- The administration's policy direction, from EO 14221 through the Great Healthcare Plan, is bipartisan in Congress and has held steady for two years. Rollback risk looks low. The bigger risk is format churn: HPT v2 to v3, TiC schema 1.0 to 2.0 to the 2027 network-level format.

### Gaps
- I found no additional 2026 executive order specific to price transparency. The search did not exhaustively rule one out.
- I did not find whether CMS shortened CAP timelines after EO 14221.

## 5. Transparency in Coverage (TiC) for health plans: 45 CFR 147.212 / 29 CFR 2590.715-2715A / 26 CFR 54.9815-2715A

### Takeaway
TiC has required plan-level in-network rate and out-of-network allowed-amount MRFs since July 1, 2022, and a member price comparison tool since 2023 (500 items) and 2024 (all items). The prescription drug MRF was never enforced. Schema 2.0 became mandatory February 2, 2026. The October 6, 2026 final rule (CMS-9882-F) restructures the files starting March 6, 2027: one in-network file per provider network instead of per plan, removal of implausible provider-service rates, quarterly instead of monthly updates, an out-of-network claims threshold of 11 instead of 20, attestation, and new Taxonomy/Utilization/Text files. It also restarts the drug file, with first postings in December 2027.

### Cited Findings
- **Original rule (HISTORICAL baseline):** The TiC final rules were issued November 12, 2020 (85 FR 72158) and apply to non-grandfathered group health plans and individual and group market issuers — [Federal Register 2020-24591](https://www.federalregister.gov/documents/2020/11/12/2020-24591/transparency-in-coverage); [CMS TiC schema repo README](https://github.com/CMSgov/price-transparency-guide)
- **In-network and allowed-amount MRFs:** These have been required and enforced since July 1, 2022. Files are updated monthly with a `last_updated_on` attribute. A Table of Contents file is required when multiple plans share a file — [JD Supra: TiC took effect July 1](https://www.jdsupra.com/legalnews/transparency-in-coverage-final-rule-2863820); [Managed Healthcare Executive](https://www.managedhealthcareexecutive.com/view/transparency-in-coverage-rule-officially-in-effect-what-does-it-mean-right-now); [CMS TiC schema README](https://github.com/CMSgov/price-transparency-guide)
- **Prescription drug MRF:** Enforcement was deferred August 20, 2021 (ACA FAQs Part 49) pending further rulemaking. CMS's schema repo still states that the Departments "have not promulgated any final guidance with respect to the form and manner for the Prescription Drug File," and earlier materials are "superseded" — [DOL FAQs Part 49](https://www.dol.gov/sites/dolgov/files/EBSA/about-ebsa/our-activities/resource-center/faqs/aca-part-49.pdf); [CMS TiC schema README](https://github.com/CMSgov/price-transparency-guide)
- **Self-service price comparison tool:** Required for 500 items and services in plan years beginning on or after January 1, 2023, and for all items and services from plan years beginning on or after January 1, 2024 — [Federal Register 2020-24591](https://www.federalregister.gov/documents/2020/11/12/2020-24591/transparency-in-coverage) [background, not re-verified this session]
- **Schema 2.0 (CURRENT since February 2, 2026):** CMS released TiC schema v2.0 on October 1, 2025. Files posted on or after February 2, 2026 had to use 2.0, and all March 2026 and later monthly files had to comply. The goals were to reduce file size by excluding duplicative data, consolidate provider group data, and add plan sponsor and issuer fields and clearer service-setting codes — [DOL ACA FAQs Part 70](https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/resource-center/faqs/aca-part-70); [CMS technical clarification](https://www.cms.gov/initiatives/healthplan-price-transparency/overview/resources/technical-clarification); [RubinBrown](https://www.rubinbrown.com/insights-events/insight-articles/strengthened-transparency-in-price-and-coverage-with-schema-2-0-requirements-for-hospitals-and-heal/); [Payerset](https://payerset.com/post/transparency-in-coverage-schema-2-0/)
- **Schema version on CMS GitHub today:** The `VERSION.md` file on the master branch of CMSgov/price-transparency-guide reads "2.2.1" (fetched December 13, 2026). The in-network schema still uses `provider_references` with NPI arrays (mixed Type 1 and Type 2) and TIN objects (EIN or NPI), `negotiation_arrangement` (ffs, bundle, capitation), and `negotiated_type` (negotiated, derived, fee schedule, percentage, per diem) — [CMS TiC schema repo](https://github.com/CMSgov/price-transparency-guide/tree/master/schemas/in-network-rates)
- **Proposed rule (HISTORICAL now):** CMS-9882-P was released December 19, 2025 and published December 23, 2025 (90 FR 60432). Comments were originally due February 23, 2026 and were extended to March 2, 2026. It proposed network-level in-network files with network names and enrollment counts and quarterly in-network and out-of-network files, and deferred most drug-file changes — [FR comment extension, Feb 25, 2026](https://www.federalregister.gov/documents/2026/02/25/2026-03798/private-health-insurance-transparency-in-coverage-extension-of-comment-period); [regulations.gov docket](https://www.regulations.gov/document/CMS-2025-0058-0002); [HFMA summary](https://www.hfma.org/wp-content/uploads/2026/01/510117_Transparency_in_Coverage_Proposed_Rule_Summary.pdf); [Strategic Healthcare summary](https://strategichealthcare.net/wp-content/uploads/2025/12/summary.pdf)
- **Final rule CMS-9882-F (FUTURE applicability; effective December 7, 2026):** Published October 6, 2026 (FR Doc. 2026-20447). Main changes:
  - One in-network rate file per provider network rather than per plan, with network name, identifier and product type (HMO, PPO, etc.).
  - Removal of provider-service rates unlikely to occur. CMS's example is a podiatrist billed for heart surgery.
  - In-network and out-of-network allowed-amount files move from monthly to quarterly updates.
  - The out-of-network claims threshold drops from 20 to 11.
  - New Taxonomy File (explains exclusions) and Utilization File (providers with at least one paid claim in the most recent plan year).
  - Signed attestation and named senior official, an obligation that stays with the plan even when a TPA produces the files.
  — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [IFEBP](https://www.ifebp.org/detail-pages/news/2026/10/05/departments-release-final-rule-on-transparency-in-coverage); [Payerset](https://payerset.com/pricetransparencyproject/blog/the-payer-files-get-a-rewrite/); [Claim Informatics](https://www.claiminformatics.com/post/transparency-in-coverage-final-rules-self-funded-plan-obligation); [Codeflamme](https://www.codeflamme.com/insights/transparency-in-coverage-final-rules-what-healthtech-price-tools-must-change)
- **Final rule applicability timeline:**
  - Most requirements apply 5 months after publication, on March 6, 2027. First quarterly postings are due April 1, 2027.
  - The Taxonomy File, Utilization File, Text File and "findability" link apply 11 months after publication, on September 6, 2027. One secondary source says October 1, 2027.
  - The first Utilization File must be posted by July 1, 2028.
  - The Departments planned to begin the Prescription Drug File schema in November 2026 and finalize it in May 2027. Plans then post drug files beginning December 2027 (one source says December 1, 2027) and monthly thereafter. The new attestation, accessibility and file-location rules also apply to the drug file.
  — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [IFEBP](https://www.ifebp.org/detail-pages/news/2026/10/05/departments-release-final-rule-on-transparency-in-coverage); [HUB International](https://www.hubinternational.com/en-us/hub-resources/employee-benefits-compliance-bulletins/2026/10/transparency-in-coverage-final-rules-2027-compliance/); [Mintz](https://www.mlstrategies.com/mintz/pdf?id=58201)
- **Conflict on the contextual-file date:** Sources differ between September 6, 2027 and October 1, 2027. The Federal Register's "11 months after publication" wording supports September 6, 2027 — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [Neolytix](https://neolytix.com/articles/transparency-in-coverage-rule/)
- **Prescription drug file in the final rule:** It must be updated monthly. One source describes CMS's drug-price files as "deferred to December 2027" — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage)

### Inferences
- **Two payer formats in 2027:** A payer-data pipeline built on per-plan files plus Table of Contents (schema 2.x) must be rebuilt for network-level files by March–April 2027. The plan-to-rate join will then run through network identifiers and product type.
- **File sizes:** Quarterly cadence and pruning of implausible provider-service rows should shrink files sharply. TiC files currently run to petabytes industry-wide; that is general industry knowledge, not sourced here.
- **Prices visible as of December 2026:** No payer drug-price MRF data will exist before December 2027.
- **Strategy for a hospital-first API:** Payer files are the larger and messier source. A hospital-first API could add payer data after the March 2027 restructuring to avoid building against a format about to be replaced.

### Gaps
- I did not confirm whether the final rule changed the self-service price comparison tool, such as phone access aligned with No Surprises Act §114, or the Table of Contents structure.
- I did not find the drug file's final required data elements (e.g., NDC-level negotiated rates and historical net prices) or whether the final rule makes it quarterly.
- I did not find TiC enforcement statistics (CMPs against issuers or plans).

## 6. No Surprises Act: Good Faith Estimates (GFE) and Advanced EOB (AEOB)

### Takeaway
GFEs for uninsured and self-pay patients have been required and enforced since January 1, 2022. The insured-patient GFE-to-plan and AEOB requirements are still not in effect as of 2026; enforcement is deferred pending rulemaking tracked as CMS-9900. That is why the hospital MRF and TiC price comparison tool remain the main pre-service price data for insured patients.

### Cited Findings
- **Uninsured/self-pay GFE:** In effect and enforceable — [CareRoute](https://www.careroute.ai/blog/good-faith-estimate); [MedPrecision](https://www.medprecisionbilling.com/resources/good-faith-estimate-requirements-no-surprises-act/); [NY DFS](https://www.dfs.ny.gov/consumers/health_insurance/protections_federal_no_surprises_act). The January 1, 2022 effective date is background knowledge.
- **AEOB and insured GFE:** "HHS is not enforcing that part until it issues new regulations." The rule (CMS-9900) was listed at the Proposed Rule Stage on the Spring 2025 Unified Agenda. Secondary sources say it was still not finalized as of spring 2026, and expected timing (around March 2026) may have slipped — [USC Schaeffer, Nov 12, 2025](https://schaeffer.usc.edu/research/the-unfinished-work-of-the-no-surprises-act-cost-transparency-for-planned-care/); [CoveredUSA](https://coveredusa.org/en/blog/advanced-eob-no-surprises-act); [American Billing Association](https://americanbillingassociation.com/guides/no-surprises-act)
- Senators have urged the Departments to "promulgate rulemaking for these critical provisions" — [HFMA](https://www.hfma.org/fast-finance/cms-plans-gfe-aebo-rules/)
- Commentators have called the payer and provider transparency requirements overlapping and "opaque" — [National Law Review](https://natlawreview.com/article/opaque-price-transparency-requirements-payors-and-providers)

### Inferences
- If an AEOB rule is eventually finalized, providers would have to send GFEs to plans electronically, likely via standards-based APIs. That would create a second, patient-specific price data channel. It complements rather than replaces MRF-derived "list" prices.

### Gaps
- I could not confirm whether a CMS-9900 proposed rule was published between spring and December 2026; the search budget ran out.

## 7. CMS enforcement in practice

### Takeaway
CMS enforces through a compliance review, then a warning notice, then a corrective action plan (CAP), and finally a CMP. Penalties are rare compared with warnings. CMS lists about 28 hospitals fined since June 2022, against thousands of reviews. Spring 2026 brought the biggest enforcement wave yet: 519 noncompliance letters between April and early June 2026. The CY2026 rule added a 35% discount for hospitals that skip an ALJ hearing.

### Cited Findings
- **Process:** CMS may issue a warning notice, request a CAP, or impose a CMP and publicize it on a CMS website. Hospitals must acknowledge warning notices (from CY2024) — [CMS MLN7215754 (March 2026)](https://www.cms.gov/files/document/mln7215754-hospital-price-transparency.pdf); [Becker's](https://www.beckershospitalreview.com/finance/hospital-price-transparency-in-2026-4-things-to-know/); [Crowell](https://www.crowell.com/en/insights/client-alerts/cms-finalizes-cy-2024-outpatient-prospective-payment-and-ambulatory-surgical-center-payment-systems-rule)
- **First CMPs (June 2022):** Northside Hospital Atlanta was fined $883,180 for not clearly identifying its location in the searchable list, per CMS. Northside Hospital Cherokee was fined $214,320 for having "no consumer-friendly list of standard charges." One outlet printed $833,180, which conflicts with the others — [Healthcare Dive](https://www.healthcaredive.com/news/cms-issues-first-price-transparency-fines-to-two-georgia-hospitals/625180/); [Fierce Healthcare](https://www.fiercehealthcare.com/providers/after-months-warnings-cms-begins-handing-out-fines-hospitals-failing-price-transparency); [RevCycleIntelligence](https://revcycleintelligence.com/news/georgia-hospitals-fined-for-hospital-price-transparency-violations)
- **Cumulative CMPs:**
  - "CMS reports 28 hospitals fined" across all years, per mid-2026 reporting — [Becker's](https://www.beckershospitalreview.com/finance/hospitals-received-price-transparency-warnings-but-few-penalties-in-2026/)
  - As of October 2026, CMS had "publicly listed financial penalties against just 28 hospitals nationwide" — [Show-Me Institute](https://showmeinstitute.org/article/health-care/missouris-new-price-transparency-law/)
  - A third-party analysis of CMS's enforcement page (last modified June 11, 2026) counts 29 penalty notices across 28 hospitals, plus 3 matters under review, out of 11,440 enforcement-dataset actions — [Fonteum](https://fonteum.com/research/hospital-price-transparency-enforcement-2026)
  - Another blog reports 27 hospitals fined totaling "well over $5 million" since June 2022, with 2025 the busiest year (10 fines) — [CoveredUSA](https://coveredusa.org/en/blog/hospitals-fined-price-transparency-cms-2025-2026) (secondary, unverified)
- **2026 fines:** Pinnacle Hospital (Indiana) is the only hospital reported fined in 2026: $51,615 in February 2026 and a second penalty of $40,356 in June 2026 — [Becker's](https://www.beckershospitalreview.com/finance/hospitals-received-price-transparency-warnings-but-few-penalties-in-2026/)
- **Spring 2026 enforcement wave:** HHS/CMS sent 519 noncompliance letters (warning notices or CAP requests) from April to early June 2026 to hospitals in every state except Alaska. Texas had the most (42), and Ascension received 13 across several states. Some outlets reported that many flagged issues were minor formatting errors that were fixed quickly — [Fierce Healthcare](https://www.fiercehealthcare.com/providers/hundreds-hospitals-warned-over-price-transparency-failings-ap-reports); [Becker's](https://www.beckershospitalreview.com/finance/hospitals-received-price-transparency-warnings-but-few-penalties-in-2026/); [HealCity](https://healcity.co/news/hospital-price-transparency-enforcement-519-letters-2026); [Medlearn/RACmonitor](https://medlearn.com/racmonitor/price-transparency-enforcement-back-in-the-spotlight/)
- **Public enforcement dataset:** CMS publishes "Hospital Price Transparency Enforcement Activities and Outcomes" on data.cms.gov. It lists hospital or location name, address, outcome or action after review, and date. Snapshots are dated, for example 2025-04-01 and 2026-07-01. CMS notes it "may not reflect all enforcement activities" since reviews began January 1, 2021 — [data.cms.gov dataset](https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities/hospital-price-transparency-enforcement-activities-and-outcomes); [methodology](https://data.cms.gov/resources/hospital-price-transparency-enforcement-activities-and-outcomes-methodology); [data.gov 2026-07-01 snapshot](https://catalog.data.gov/dataset/hospital-price-transparency-enforcement-activities-and-outcomes-2026-07-01)
- **Example CMP notice:** CMS publishes redacted CMP notices, for example "cmp-notice-community-care-redacted" — [CMS CMP notice PDF](https://www.cms.gov/files/document/cmp-notice-community-care-redacted.pdf)
- **Penalty formula:** See Section 2. The maximum is $5,500 per day (about $2.0M per year) for hospitals with more than 550 beds. From January 1, 2026 a 35% reduction applies if the hospital waives an ALJ hearing, except for hospitals with no MRF or no consumer display — [Cleverley](https://www.cleverleyassociates.com/blog/cy26-opps-final-rule-hospital-price-transparency-change/); [NAHRI](https://nahri.org/articles/cms-begin-enforcing-new-price-transparency-requirements-april-1)
- **Compliance trend analysis:** A vendor tallied MRF compliance across 5,419 hospitals in 2026 — [Gigasheet](https://gigasheet.com/post/how-many-hospitals-comply-price-transparency-2026) (vendor; methodology not reviewed)

### Inferences
- **Fines are rare:** Fewer than 30 fines in about 4.5 years means CMS mostly works through warnings and CAPs. A file can be noncompliant or inaccurate for months before CMS acts.
- **Data quality cannot be assumed:** An API should run its own validation (CMS validator rules, conditional requirements) and expose per-hospital quality scores.
- **Enforcement data as a product feature:** The CMS enforcement dataset is public and could feed compliance-history attributes in the API.

### Gaps
- I did not obtain a complete CMS-sourced list of all ~28 fined hospitals with amounts and dates. The CMS enforcement page was not reachable, and the CoveredUSA list was not opened.
- Exact totals of warning notices and CAP requests are not confirmed. A vendor-blog figure circulating in 2026 (2,291 warning notices, 1,331 CAP requests, 27 CMPs "through early 2026") could not be tied to a primary CMS source.
- I found no 2026 court decision on HPT CMPs, such as an ALJ or Departmental Appeals Board appeal outcome.

## 8. Federal legislation (codification and expansion)

### Takeaway
No federal statute codifying hospital or payer price transparency had been enacted as of December 2026. Two bipartisan vehicles advanced in summer 2026:
- **House H.R. 9393 (Lower Costs, More Transparency Act of 2026):** E&C reported it 45–0 on July 21, 2026. Its hospital provisions would start January 1, 2028.
- **Senate S. 2355 (Patients Deserve Price Tags Act):** HELP reported it July 27, 2026. It would extend "actual price" disclosure to ASCs, imaging centers and clinical labs.

The February 3, 2026 appropriations law carried PBM reforms but, as far as I found, no hospital price transparency provisions.

### Cited Findings
- **H.R. 5378 (118th Congress, HISTORICAL):** Lower Costs, More Transparency Act. Passed the House December 11, 2023 by 320–71 under suspension. The Senate never passed it — [GovTrack](https://www.govtrack.us/congress/bills/118/hr5378); [Fierce Healthcare](https://www.fiercehealthcare.com/payers/house-price-transparency-legislation-bill-passes-two-thirds-vote); [HFMA](https://www.hfma.org/price-transparency/house-passes-bill-to-codify-healthcare-price-transparency-expand-site-neutral-payment/)
- **H.R. 9393 (119th Congress, PENDING):** Lower Costs, More Transparency Act of 2026.
  - Introduced June 23, 2026 by Rep. Guthrie with Rep. Pallone. Referred to Energy and Commerce, Ways and Means, and Education and Workforce.
  - E&C ordered it reported in the nature of a substitute 45–0 on July 21, 2026.
  - Text fragments show each hospital "operating within the United States" must comply "starting January 1, 2028," with civil penalties scaled by bed count, plus cost-sharing transparency and provider tool standards.
  — [Congress.gov H.R. 9393](https://www.congress.gov/bill/119th-congress/house-bill/9393); [govinfo bill text (IH)](https://www.govinfo.gov/app/details/BILLS-119hr9393ih); [AMCP](https://www.amcp.org/letters-statements-analysis/house-energy-and-commerce-committee-advances-lower-costs-more-transparency-act); [E&C LCMT page](https://energycommerce.house.gov/LCMT)
- **H.R. 9393 floor status (CONFLICT):** The E&C LCMT page reportedly carries a December 1, 2026 press release celebrating "passage." Congress.gov and TrackGov records reviewed show only committee action — [E&C LCMT page](https://energycommerce.house.gov/LCMT); [TrackGov](https://trackgov.com/dashboard/usa/federal/bills/bill/6a4367c84b2163648a768b2e/lower-costs-more-transparency-act-of-2026-hr-9393)
- **S. 2355 Patients Deserve Price Tags Act (119th Congress, PENDING):**
  - Introduced July 2025 by Sens. Marshall and Hickenlooper. House companion H.R. 5582.
  - Featured at a HELP "Member Day" hearing in March 2026. Marked up July 22, 2026; reports put the vote at 22–1 or 21–1.
  - Reported by Sen. Cassidy with an amendment in the nature of a substitute on July 27, 2026, and placed on the Senate Legislative Calendar.
  — [Congress.gov S. 2355](https://www.congress.gov/bill/119th-congress/senate-bill/2355); [govinfo reported text](https://www.govinfo.gov/content/pkg/BILLS-119s2355rs/xhtml/BILLS-119s2355rs.html); [AHA News, July 22, 2026](https://www.aha.org/news/headline/2026-07-22-aha-comments-price-transparency-other-healthcare-bills-considered-during-senate-help-committee-markup); [AMCP](https://www.amcp.org/sites/default/files/2026-04/legupdate_pdptact_32526.pdf); [WND/Daily Signal, July 2026](https://wnd.com/2026/07/patients-deserve-price-tags-hospital-lobby-takes-hit/?amp=&amp=)
- **S. 2355 content:**
  - Requires hospitals, ASCs, imaging centers and clinical laboratories to publicly disclose actual prices, including negotiated rates and discounted cash prices, plus standard charges and ownership information.
  - Codifies the HPT and TiC rules.
  - Entitles patients to EOBs and itemized bills, and lets employers analyze plan claims data.
  - The AHA cited "serious concerns about administrative burdens."
  — [AHA News](https://www.aha.org/news/headline/2026-07-22-aha-comments-price-transparency-other-healthcare-bills-considered-during-senate-help-committee-markup); [Health Affairs Forefront, Nov 24, 2025](https://www.healthaffairs.org/do/10.1377/forefront.20251124.83108/); [PatientRightsAdvocate](https://www.patientrightsadvocate.org/blog/senate-help-committee-poised-to-advance-bipartisan-patients-deserve-price-tags-act); [MyPolicyHub summary](https://mypolicyhub.com/insights/summary-of-bipartisan-marshall-hickenlooper-patients-deserve-price-tags-act-s-2355/)
- **Other committee activity:** House committees advanced healthcare transparency bills in 2026, per a radiology society update that included imaging-related provisions — [ACR](https://www.acr.org/News-and-Publications/2026/house-committees-healthcare-transparency-bills)
- **Consolidated Appropriations Act, 2026 (H.R. 7148, signed February 3, 2026):** Contains PBM reforms:
  - Semiannual PBM reporting to self-funded plans.
  - 100% rebate pass-through.
  - Broker and consultant compensation disclosure extended to PBMs.
  - Generally effective for plan years beginning 30 months after enactment, which is January 1, 2029 for calendar-year plans.
  - I found no hospital price transparency provisions in the sources reviewed.
  — [Morgan Lewis](https://www.morganlewis.com/pubs/2026/02/consolidated-appropriations-act-of-2026-the-new-landscape-of-pbm-fiduciary-oversight); [Groom](https://www.groom.com/resources/drug-pricing-and-plan-contracting-practices-under-scrutiny-pbm-and-tpa-reforms-in-the-consolidated-appropriations-act-2026/); [Mercer](https://www.mercer.com/en-us/insights/us-health-news/extensive-pbm-transparency-reforms-now-law/); [Pharmacy Times](https://www.pharmacytimes.com/view/pbm-reform-within-2026-appropriations-bill-signed-into-law)

### Inferences
- **If enacted:** Either bill would give the rules statutory footing, insulating them from future administrations, and S. 2355 would add ASC, imaging and lab price files. H.R. 9393's hospital provisions start January 1, 2028, and any statutory changes would likely need implementing regulations. Realistically, 2028 or later is the earliest date new provider types would publish under federal law.
- **Lame-duck window:** The 119th Congress ends January 3, 2027. Bills not enacted by then must be reintroduced in the 120th Congress. That is general knowledge of congressional procedure.

### Gaps
- I could not confirm whether H.R. 9393 passed the House around December 1, 2026; the evidence conflicts. I found no Senate floor action on S. 2355.
- I found no 2025–2026 information on the "Health Care PRICE Transparency Act 2.0." I could not confirm whether it was reintroduced in the 119th Congress or folded into S. 2355.
- Detailed effective dates and data elements of S. 2355 as reported, and of H.R. 9393's ASC, lab and imaging provisions if any, were not obtained.

## 9. State laws that go beyond federal rules

### Takeaway
A growing number of states tie hospital debt collection to price-transparency compliance:
- **Colorado (2022):** the clearest model, with a private right of action.
- **Missouri:** HB 2372, effective August 28, 2026.
- **Others:** Arizona, Maine, Virginia and Indiana are reported, but those provisions were unverified this session.

Texas codified the federal rule in 2021 (SB 1137, Health & Safety Code ch. 327) with its own CMPs and in 2025 sought to extend it to freestanding ERs, ASCs and urgent care (SB 331). Many more states had collection-ban bills pending in 2025–2026.

### Cited Findings
- **Colorado HB22-1285 (CURRENT):**
  - Signed June 8, 2022; effective August 10, 2022.
  - Bars hospitals from collection actions against patients if the hospital was not in material compliance with federal HPT rules on the date of service.
  - Gives patients a private right of action.
  - Collection must stop while a compliance suit is pending.
  - SB23-252 (2023) added state monitoring of hospital compliance.
  — [HB22-1285 signed text](https://content.leg.colorado.gov/sites/default/files/2022a_1285_signed.pdf); [Mondaq](https://www.mondaq.com/unitedstates/compliance/1215128/colorado-raises-stakes-for-hospitals-that-don39t-comply-with-price-transparency-law); [PatientRightsAdvocate](https://www.patientrightsadvocate.org/coloradotransparency); [Georgetown CHIR](https://chir.georgetown.edu/state-efforts-to-improve-price-transparency/); [SB23-252 text](https://content.leg.colorado.gov/sites/default/files/documents/2023A/bills/2023a_252_01.pdf)
- **Texas SB 1137 (87th Legislature, 2021; CURRENT):**
  - Added Health & Safety Code Chapter 327 ("Disclosure of Prices"), effective September 1, 2021, so the federal rule survives any federal rollback.
  - HHSC enforces through notices of material violation and CAPs (Sec. 327.007).
  - Per-day penalty caps are tiered by hospital gross revenue, e.g., $10/day under $10M and $100/day for $10M to under $100M. The Baker Institute criticized them as too lenient.
  — [SB 1137 enrolled](https://capitol.texas.gov/tlodocs/87R/billtext/html/SB01137F.htm); [Tex. H&S Code §327.007](https://texas.public.law/statutes/tex._health_&_safety_code_section_327.007); [Texas HHSC SB 1137 FAQ](https://www.hhs.texas.gov/sites/default/files/documents/sb-1137-hospital-price-transparency-faq.pdf); [Baker Institute](https://www.bakerinstitute.org/research/are-texas-hospitals-practicing-price-transparency)
- **Texas collection-ban premise (not confirmed):** The search did not confirm that SB 1137 itself bars collection by noncompliant hospitals; Turquoise's tracker lists Texas as fines-based. 2025 bill HB 1314 contains language barring third-party collection action for violations of a Chapter 324 estimate provision; enactment not confirmed — [Turquoise state tracker](https://turquoise.health/tqu/state-level-price-transparency-legislation/); [HB 1314 text](https://capitol.texas.gov/tlodocs/89R/billtext/html/HB01314F.htm)
- **Texas 2025 expansion (SB 331, 89th Legislature):** Would extend disclosure duties to freestanding ERs, urgent care and retail clinics, ASCs, outpatient clinics, birthing centers and other HHSC-regulated acute care facilities, with administrative penalties. The analysis lists the effective date as on passage or September 1, 2025. Final enactment is not confirmed here — [SB 331 bill analysis (enrolled)](https://capitol.texas.gov/tlodocs/89R/analysis/html/SB00331F.htm); [SB 331 text](https://capitol.texas.gov/tlodocs/89R/billtext/html/SB00331F.htm)
- **Missouri (CURRENT from August 28, 2026):**
  - Bars hospitals from collection action on debt for services provided while the hospital was "materially out of compliance" with federal HPT rules.
  - The trigger requires a federal CMP or an official HHS determination that deficiencies weren't corrected.
  - Patient remedies include refunds, a penalty equal to the debt, dismissal of court actions, fees, and removal of credit-report entries.
  - The vehicle appears to be SS/SCS/HCS/HB 2372 (2026); SB 1267 was similar.
  — [Show-Me Institute](https://showmeinstitute.org/article/health-care/missouris-new-price-transparency-law/); [Missouri Senate SB 1267 page](https://www.senate.mo.gov/BillTracking/Bills/BillInformation?year=2026&billid=391); [Missouri Hospital Association 2026 session summary](https://mhanet.imgix.net/fs_public/2026-Legislative-Summary.pdf?dl=)
- **Florida HB 7089 (2024; CURRENT):**
  - Limits hospitals' and ASCs' "extraordinary collection actions" (lawsuits, garnishment, liens) during grievances and for 30 days after notice.
  - Sets a 3-year statute of limitations on medical debt and exempts up to $10,000 of property.
  - Requires facilities to post shoppable-service charges or offer a compliant price estimator.
  - Whether it bars collection specifically for price-transparency noncompliance was not confirmed here.
  — [FL House final bill analysis](https://www.flsenate.gov/Session/Bill/2024/7089/Analyses/h7089z1.HHS.PDF); [FL Senate bill summary](https://www.flsenate.gov/Committees/BillSummaries/2024/html/7089); [Americollect](https://www.americollect.com/2024/04/florida-legislature-passes-medical-debt-reform-with-hb-7089/)
- **Minnesota:**
  - The "Hospital Pricing Transparency Act" (Minn. Stat. §62J.823). 2023 legislation requires hospitals to post standard charges online.
  - §62J.806 sets medical debt collection policy; I did not confirm whether it links to transparency compliance.
  - Most hospitals also have agreements with the Attorney General on uninsured pricing and collections.
  — [Minn. Stat. ch. 62J](https://www.revisor.mn.gov/statutes/cite/62J/full); [MDH hospital charges posting](https://www.health.state.mn.us/data/economics/docs/hospcharges.pdf)
- **Arizona:** The Department of Health Services oversees federal HPT compliance and publicly posts noncompliant hospitals. An NAIC document says Arizona also bars collection for services during noncompliance; this is less certain — [Georgetown CHIR](https://chir.georgetown.edu/state-efforts-to-improve-price-transparency/); [NAIC document](https://content.naic.org/sites/default/files/inline-files/mi-enhanced-health-care-price-transparency_0.pdf)
- **Maine LD 953:** Listed as passed, with a ban on collections by hospitals not compliant with federal rules (third-party tracker, unverified) — [Turquoise state tracker](https://turquoise.health/tqu/state-level-price-transparency-legislation/)
- **Virginia:** Requires hospitals to comply with federal HPT rules (Va. Code §32.1-137.05, per tracker). HB 1059 (2024) would bar noncompliant hospitals from collecting on elective services and require refunds; enactment not confirmed — [Georgetown CHIR](https://chir.georgetown.edu/state-efforts-to-improve-price-transparency/); [HB 1059 (2024) text](https://legacylis.virginia.gov/cgi-bin/legp604.exe?241+ful+HB1059+hil=)
- **Indiana SB 225 (2026):** Reported to bar noncompliant hospitals from pursuing medical debt for services during the noncompliant period, effective July 1, 2026 (consumer site; unverified) — [CareRoute](https://www.careroute.ai/states/indiana-medical-bill-rights)
- **Oklahoma and Washington (2025):** Oklahoma SB 889 (effective November 2025) requires price lists to include gross charges. Washington SB 5493 aligns state hospital pricing transparency with federal law — [Source on Healthcare](https://sourceonhealthcare.org/jurisdiction/washington/?print=pdf-search)
- **Pending or failed bills:**
  - New York S9711 would bar money judgments on medical debt by noncompliant hospitals — [NY Senate](https://www.nysenate.gov/legislation/bills/2025/S9711)
  - Hawaii SB2277 (2026) would create a process to challenge collections by noncompliant hospitals — [HI SB2277](https://data.capitol.hawaii.gov/sessions/session2026/bills/SB2277_SD1_.HTM)
  - New Mexico HB244 (2026) would prohibit collection by noncompliant hospitals — [NM agency analysis](https://www.nmlegis.gov/Sessions/26%20Regular/AgencyAnalysis/HB0244_665.pdf)
  - Michigan SB 95 (2025–26) would bar collection without material compliance — [MI SB 95](https://legislature.mi.gov/documents/2025-2026/billintroduced/Senate/htm/2025-SIB-0095.htm)
  - A Louisiana bill would bar collection by noncompliant hospitals — [LA bill](https://www.legis.la.gov/Legis/ViewDocument.aspx?d=1447762)
  - Montana SB 364 (cap at 250% of Medicare) died — [Turquoise tracker](https://turquoise.health/tqu/state-level-price-transparency-legislation/)
- **Model policy:** ALEC's model Hospital Price Transparency Act includes a collection bar and administrative penalties — [ALEC](https://alec.org/model-policy/hospital-price-transparency-act/). An NHCSL 2025 resolution urges states to bar collections until compliance — [NHCSL](https://nhcsl.org/resources/resolutions/2025/2025-11/). A United States of Care February 2026 one-pager recommends the same — [USofC](https://unitedstatesofcare.org/wp-content/uploads/2026/02/Hospital-Price-Transparency-One-Pager.pdf)
- **No enacted law found:** For Tennessee, Georgia, Oregon or California, I found no enacted hospital-specific price-transparency law this session. An undated tracker marks Georgia, Oregon and California "No" — [Turquoise tracker](https://turquoise.health/tqu/state-level-price-transparency-legislation/); [Tennessee State Action, Source on Healthcare](https://sourceonhealthcare.org/states/tennessee/)

### Inferences
- **Compliance evidence as a product:** In states with collection bans (CO, MO, and possibly AZ, ME, IN, VA), a hospital's posting history on a given date of service has legal and financial value. Timestamped, archived snapshots of hospital MRFs could be a product: compliance evidence for patients, attorneys and hospitals.
- **Most bans hinge on federal findings:** Missouri's and similar triggers depend on a CMS CMP or determination. With fewer than 30 federal CMPs, their practical bite is limited unless states run their own compliance reviews, as Colorado does.
- **Texas as a separate regime:** If SB 331 was enacted, Texas would be the first state requiring ASC and freestanding-ER price files. That would mean non-hospital MRFs to ingest in Texas before any federal expansion.

### Gaps
- I could not verify the enrolled text or enactment status for Missouri HB 2372, Indiana SB 225, Maine LD 953, Virginia HB 1059, Texas SB 331, Arizona's collection bar, or California AB 1092.
- I found no data on whether Tennessee or Georgia enacted price-transparency laws in 2025–2026.
- I found no comprehensive, current 50-state tracker. Georgetown CHIR's page is roughly 2.5 years old.

## 10. Who may use the data: licensing, terms of use, bot blocking, click-through agreements

### Takeaway
Federal rules require hospital MRFs to be free, require no account, password or personal information, and be accessible to automated searches and direct downloads. CMS's FAQs treat CAPTCHA and "blocking codes" as prohibited barriers, and the 2024 `cms-hpt.txt` requirement exists specifically to support automated discovery. The regulations say nothing explicit about downstream use rights or click-through terms. The main IP constraint on redistributing the data is AMA copyright in CPT (and ADA copyright in CDT) code descriptors. TiC files carry parallel public-access duties, and from September 2027 a Text File and "findability" link.

### Cited Findings
- **Automated access:** The MRF must be available "to automated searches and direct file downloads through a link posted on a publicly available website" — [45 CFR Part 180 (eCFR)](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-E/part-180), as quoted in search results. CMS FAQs (CY2022 era) list "blocking codes" and CAPTCHA as barriers to automated searches that are not permitted — [FHA-hosted CMS FAQ](https://thefga.org/wp-content/uploads/2023/06/hospital-price-transparency-frequently-asked-questions_Updated_11.29.22.pdf)
- **No account or personal information:** The MRF must be free of charge and available without creating an account or password and without submitting personal identifying information — [45 CFR 180.50(d)(3) (eCFR)](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-E/part-180) [background, not re-verified this session]
- **robots.txt:** A 2026 secondary policy write-up says files must not be blocked by paywalls, CAPTCHAs, or "search engine exclusion protocols (such as restrictive robots.txt files)." That is commentary, not regulatory text, and the source is low-reliability — [healthinquire.com, Oct 2026](https://www.healthinquire.com/2026/10/policy-alert-cms-enforces-new.html)
- **Discovery file:** `cms-hpt.txt` at the root of the MRF host site (45 CFR 180.50(d)(6), effective January 1, 2024) "supports automated searches for MRFs" — [Spreadrun guide](https://www.spreadrun.com/guides/hospital-price-transparency-file-requirements-2026); [CMS HPT tools](https://cmsgov.github.io/hpt-tool/)
- **CMS tooling license:** CMS's HPT validator code is public domain (CC0 1.0) — [CMSgov/hpt-tool README](https://github.com/CMSgov/hpt-tool)
- **Code-set licensing:** Hospital pages reproduce AMA CPT end-user license terms, e.g., "license to use CPT for any use not authorized herein must be obtained through the AMA." CDT point-and-click licenses limit use to internal purposes and bar resale and derivative or commercial use — [CCHD-WA pricing transparency page](https://cchd-wa.org/pricing-transparency-bk/); [CGS Medicare CDT license page](https://www.cgsmedicare.com/articles/cope173270.html)
- **TiC public-access parallel:** The final rule's new attestation, accessibility and file-location requirements apply to all TiC files, including the future drug file. A Text File and "findability" link become applicable 11 months after publication (about September 6, 2027) — [Federal Register 2026-20447](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage); [IFEBP](https://www.ifebp.org/detail-pages/news/2026/10/05/departments-release-final-rule-on-transparency-in-coverage)

### Inferences
- **Bot blocking is noncompliance:** Under the federal rule, a hospital that blocks automated download of its MRF (CAPTCHA, bot walls, login, personal-information forms) is out of compliance. That gives a crawler-based API strong regulatory cover for automated collection of the MRF itself, though not necessarily of other site content. Hospital website terms of use that purport to restrict scraping likely conflict with the rule's intent as applied to the MRF. Whether such terms are enforceable against downstream commercial reuse is unresolved in what I found and needs legal review.
- **Facts versus code descriptors:** The prices are facts, and courts upheld their compelled disclosure as "factual and uncontroversial." The higher-risk element for a commercial API is redistributing CPT and CDT descriptions. A common mitigation is to serve codes only, or license CPT from the AMA. This is a legal-planning item, not a sourced conclusion.

### Gaps
- I found no CMS FAQ or rule text that explicitly addresses hospital-imposed click-through terms, licenses, or limits on commercial reuse of MRF data. This should be checked directly in the CMS HPT FAQs (cms.gov was blocked) and with counsel.
- I found no litigation over scraping or reuse of hospital or TiC MRF data.
- The exact robots.txt position of CMS was not confirmed from a primary source.
