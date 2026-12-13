# Competitive Landscape: US Healthcare Price Transparency Data and API Vendors (as of December 2026)

Research notes for a new entrant planning a centralized, developer-friendly price transparency API. Compiled 2026-12-13.

**Method and source caveats (read first):**
- Most findings come from web search result summaries. In this session the page-fetch tool could not reach most sites (turquoise.health, cms.gov, businesswire.com, fiercehealthcare.com, payerprice.com, apis.io, iqvia.com and others did not resolve), so many facts were not read on the primary page. Treat specific numbers as "as reported", and re-check the primary page before using them in a public deliverable.
- GitHub was reachable. Several facts were verified directly from public GitHub repos: Turquoise's official SDK and OpenAPI file, Payerset's documentation repo, RateCommons, CostKits, Loa Care, Pipeworx, clear-pricer-mcp, and third-party API profiles by API Evangelist.
- API Evangelist profiles (github.com/api-evangelist/*) are independent third-party assessments of public API artifacts. Their "Kin Score" and "Agent readiness" figures are that firm's rubric, not an industry standard. They are useful as a like-for-like comparison of developer-facing artifacts.
- The shared web-search budget ran out partway through. Payerset funding and pricing, Healthcare Bluebook, HealthJoy, Centivo, Curative, Milliman, Mphasis, CompareMaine and NH HealthCost could not be researched in depth. They are listed under Gaps.

---

## 1. Commercial data/API vendors: who they are, what they cover, how they deliver, who buys, pricing, funding, strengths and weaknesses

### Takeaway
The commercial market has split into three groups.
- **Enterprise "price intelligence" platforms** (Turquoise, Serif, Payerset, Gigasheet, Clarify, Trilliant) sell mainly to providers, payers, employers and life sciences. They use quote-only annual contracts and demo-gated access.
- **Navigation, benefits and payments incumbents** (H1/Ribbon, Zelis/Sapphire, Garner, Sidecar, Castlight/apree, Kyruus/RevSpring, MDsave/Tendo, FAIR Health) use price data as one input to a larger product.
- **A fast-growing long tail of 2024-2026 micro-entrants and open projects** (PayerPrice, PayerBenchmark, ClearCost API, PriceTransparency.io, Medprice AI, MedRates, Loa Care, CostKits, RateCommons and others) offer self-serve free tiers and MCP servers.

Turquoise Health is the clear leader in capital and developer surface. It raised a $40M Series C in March 2026 and launched a documented Consumer Pricing API, official SDKs and a hosted MCP server in 2026. Its production access is still sales-gated.

### Cited Findings

#### Turquoise Health (San Diego; founded 2020): market leader
- **Funding:**
  - $40M Series C announced March 17, 2026, led by Oak HC/FT, with Andreessen Horowitz, Adams Street Partners and Yosemite participating — [PharmiWeb (Business Wire release)](https://www.pharmiweb.com/press-release/2026-03-17/turquoise-health-announces-40-million-series-c-to-become-the-operating-system-for-healthcare-contra); [Axios Pro](https://www.axios.com/pro/health-tech-deals/2026/03/17/exclusive-turquoise-health-raises-40m-for-health-care-pricing)
  - Total raised is reported inconsistently: $95.3M per a spokesperson to [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments), $95M per [MedCity News](https://medcitynews.com/2026/03/turquoise-healthcare-payment/), and about $100M per [MobiHealthNews](https://www.mobihealthnews.com/news/turquoise-health-raises-40m-healthcare-price-transparency-platform).
  - The prior round was $30M in January 2024 — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments). An earlier $20M round came with the launch of a direct contracting platform — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/price-transparency-startup-turquoise-health-banks-20m-rolls-out-direct-contracting). The date of the $20M round was not verified this session.
  - Dealroom lists a $160M valuation for the Series C. This is a third-party figure, not confirmed by the company — [Dealroom](https://dealroom.co/companies/turquoise-health/).
- **Strategy:** Turquoise is repositioning from "analyzing prices" toward being the "operating system for healthcare contracts and payments". The stated long-term goal is "automated, same-day payments". Payments are an aspiration, not a shipped feature — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments); [SiliconANGLE](https://siliconangle.com/2026/03/17/turquoise-vows-bring-transparent-pricing-day-payments-healthcare-raising-40m/)
- **Products:**
  - **Clear Rates** merges MRFs, claims and Medicare benchmarks into "one clear, auditable rate for every payer-provider pair".
  - **Contracts** uses AI to label "over 65,000 contracts" — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments); [Turquoise Clear Rates page](https://turquoise.health/platform/clear-rates-and-data-assets)
  - **"Clear Contracts"** appears only in a venture-tracker description, not in press coverage, so the product name is unconfirmed — [venturecapitaltracker](https://venturecapitaltracker.com/startup/turquoise-health)
  - Turquoise also sells market-intelligence, contract-intelligence and precision-contracting tiers. It generates CMS-compliant hospital MRFs (its hospital compliance product) and publishes free tools: Medicare Pricer, payer transparency scores and a hospital transparency tracker — [API Evangelist profile](https://github.com/api-evangelist/turquoise-health)
  - Turquoise acquired part of Bramble Health's assets and hired its CEO Molly Moore in April 2024 — [Turquoise blog](https://turquoise.health/resources/blog/turquoise-health-acquires-bramble-health); [Hashed Health](https://www.hashedhealth.com/bramble-health-acquisition)
- **Developer surface (2026):**
  - **Consumer Pricing API:** OpenAPI 3.1, SDK/spec version 3.2.114 dated 2026-10-27, at api.turquoise.health. It has 15 operations — `/v3/providers`, `/v3/payers`, `/v3/networks`, `/v3/packages` (Standard Service Packages), `/v3/prices/query`, `/v3/prices/statistics` and `/v3/personalized-estimates` — [turquoise-api-client openapi.json and CHANGELOG on GitHub](https://github.com/turquoisehealth/turquoise-api-client)
  - **SDKs:** official Python (`turquoisehealth-api`), TypeScript (`@turquoisehealth/api`) and C# packages generated with Fern — [GitHub](https://github.com/turquoisehealth/turquoise-api-client)
  - **Breaking change:** the October 2026 release removed the `/compare` endpoints, which signals active iteration — [CHANGELOG](https://github.com/turquoisehealth/turquoise-api-client)
  - **Auth:** OAuth 2.0 client credentials with `organization_id`. One token covers the REST API and a hosted MCP server.
  - **Personalized estimates** layer a member's live X12 270/271 eligibility and accumulators onto a negotiated rate. They need a `read:eligibility` scope and a signed BAA — [API Evangelist profile](https://github.com/api-evangelist/turquoise-health); [Turquoise start-building docs](https://turquoise.health/api/docs/start-building/)
  - **MCP:** the Consumer Pricing API and MCP server were announced alongside Turquoise signing the CMS Health Tech Ecosystem pledge (dated July 30, 2026) — [Turquoise blog](https://turquoise.health/resources/blog/weve-signed-cms-health-tech-ecosystem-stakeholder-pledge-heres-what-that-means). The MCP "Turquoise Connector" is Public Preview, remote streamable HTTP, with five workflow-shaped tools. It is listed in Claude's connector marketplace — [Turquoise connector guide](https://turquoise.health/resources/blog/guide-to-the-turquoise-connector-mcp); [Claude connector listing](https://claude.com/marketplace/connectors/turquoise); [MCP reference](https://turquoise.health/api/docs/mcp-reference/)
  - **MCP endpoint conflict:** one profile gives consumer-mcp.turquoise.health; Turquoise's guide uses mcp.turquoise.health — [API Evangelist](https://github.com/api-evangelist/turquoise-health)
  - **Coverage claimed:** 14,000+ providers, 80+ payers, 250+ payer networks — [Turquoise API data coverage](https://turquoise.health/api/docs/data-coverage/)
  - **Access:** a free demo account gives test credentials. Production access comes through sales, and SDK users must "Contact Turquoise Health to obtain API credentials" — [GitHub](https://github.com/turquoisehealth/turquoise-api-client); [Turquoise docs](https://turquoise.health/api/docs/start-building/)
  - API Evangelist scored Turquoise's public API surface highest of the pure price-transparency vendors: Kin Score 55.0 ("strong"), developer ergonomics 61.3, agent readiness 54.6 with a verified MCP server — [API Evangelist](https://github.com/api-evangelist/turquoise-health)
- **Pricing:**
  - Clear Rates and the enterprise platform are quote-only subscriptions. Life sciences plans are "priced and scoped based on the needs of each unique manufacturer" — [Turquoise life sciences plans](https://turquoise.health/plans/life-sciences); [IntuitionLabs](https://intuitionlabs.ai/software/revenue-cycle-analytics-performance/price-transparency-reporting/turquoise-health)
  - Free offerings include Instant GFE, Turquoise Verified, and up to 10,000 claims/month through the Medicare pricer for HFMA members — [HFMA](https://www.hfma.org/data-and-insights/turquoise-health/)
- **Research data:** a free dataset of 14 shoppable services for all available hospitals under a non-commercial DUA, updated irregularly — [Turquoise](https://turquoise.health/resources/blog/price-transparency-data-for-researchers)
- **Data quality signal:** a Turquoise review found UnitedHealthcare, Cigna and Elevance all have outlier rates under 5%, and Cigna's MRFs are 100% parsable — [Yahoo News syndication](https://www.yahoo.com/news/articles/national-payers-ok-price-transparency-050000155.html)
- **Partnership:** Ribbon Health (now H1) integrated Turquoise cost data in 2022 — [HIT Consultant](https://hitconsultant.net/2022/06/21/ribbon-health-turquoise-health-integration)
- **Third-party resale:** an Apify wrapper resells Turquoise-derived data at $15.00 per 1,000 price returns and requires a separate Turquoise contract — [Apify](https://apify.com/nabeelbaghoor/healthcare-price-transparency-api)

#### Serif Health (San Francisco; founded 2020; YC W22)
- **Funding:**
  - Minority growth investment from SEVA Growth (SEVA I LP), announced August 19-20, 2026. It is Serif's first outside institutional capital, terms were undisclosed, and SEVA's Shalin Mehta joins the board — [Business Wire](https://www.businesswire.com/news/home/20260819342315/en/Serif-Health-Receives-Significant-Growth-Investment-From-SEVA); [citybiz](https://www.citybiz.co/article/891892/serif-health-secures-seva-investment-to-expand-healthcare-pricing-platform/)
  - The earlier seed (about $2.5M from 1984 Ventures, Olive Tree Capital, Rebel Fund and YC) is reported by one source. A "$7.7M total" figure from another source does not reconcile with it — [digitalhealthfunding](https://digitalhealthfunding.com/serif-health-secures-fresh-investment-to-scale-its-healthcare-pricing-solutions/); [mrweb](https://www.mrweb.com/drno/news40223.htm)
  - YC profile: "building healthcare price intelligence data products and APIs" — [YC](https://www.ycombinator.com/companies/serif-health)
- **Customers:** "more than 250 organizations" on the Signal platform. Signal Ask, a natural-language query tool, launched in 2026 — [pulse2](https://pulse2.com/serif-health-seva/); [Business Wire](https://www.businesswire.com/news/home/20260819342315/en/Serif-Health-Receives-Significant-Growth-Investment-From-SEVA)
- **Coverage (company-reported, not audited):** 200+ commercial payers, 600+ networks, about 90% commercial coverage, 350B+ rates processed monthly. Serif also publishes a public payer inventory with network-quality scores, updated monthly — [Serif coverage & methodology](https://www.serifhealth.com/platform/data/coverage-and-methodology); [Serif payer inventory](https://www.serifhealth.com/inventory/payers)
- **Delivery:**
  - Signal web app: query by billing code, payer, provider, taxonomy and region, with market percentiles — [Signal](https://www.serifhealth.com/platform/products/signal)
  - REST APIs: Rates, Distributions, Find Care/provider directory, and Datasets & Extracts by EIN/NPI/taxonomy — [Serif APIs](https://www.serifhealth.com/platform/products/apis); [API Evangelist](https://github.com/api-evangelist/serif-health)
  - The company's LinkedIn advertises "real-time row-level access to nationwide price transparency data for a simple flat fee per month" — [LinkedIn](https://www.linkedin.com/company/serif-health)
- **Pricing:** an older Serif blog post (around 4 years old) said portal plus API "starts at just $1,000 a month". Current pages say "Contact for pricing" — [Serif blog](https://www.serifhealth.com/blog/announcing-our-payer-price-transparency-analytics-portal-api); [Signal page](https://www.serifhealth.com/platform/products/signal)
- **Developer experience:** API Evangelist Kin Score 25.1 ("emerging"), access clarity 7.9, developer ergonomics 22.6. Its MCP server is marked "verified" — [API Evangelist](https://github.com/api-evangelist/serif-health). Serif's public GitHub has only a GFE demo and an interview take-home: no SDK or MCP repo — [GitHub serif-health](https://github.com/serif-health)

#### Payerset (founded about 2022)
- **Data:** says it collects "every Transparency in Coverage and hospital price file published since 2022", filters "ghost rates", and links rates to claims and remits — [Fierce Healthcare, Oct 1 2026](https://www.fiercehealthcare.com/ai-and-machine-learning/payerset-launches-ai-powered-research-assistant-turn-price-transparency). The Fierce piece says Payerset "launched four years ago" (same source).
- **Method:** produces denormalized fee schedules (one representative rate per provider × code × entity type × plan type, chosen by a priority algorithm). TiC data is refreshed quarterly and benchmarked to Medicare PFS, DRG and CLFS. The data is delivered as hive-partitioned Parquet by billing-code prefix and NPI prefix — [Payerset docs: algorithm](https://github.com/payerset/docs/blob/main/data-lake/payerset-price-transparency-algorithm.md)
- **Delivery:**
  - Web platform with historical rates over time, added December 2024 — [Payerset release notes](https://github.com/payerset/docs/blob/main/using-the-payerset-platform/release-notes.md)
  - Data Lake API: Rates, Providers (NPI/TIN), Billing Codes, Payers and Hospital MRF discovery, with x-api-key auth — [API Evangelist](https://github.com/api-evangelist/payerset)
  - AWS Marketplace listings (e.g. a Cigna dataset) with contract-based pricing — [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-xtvpjnql5tbgg)
  - IQVIA Data Marketplace partnership. This is a partnership, not an acquisition: no acquisition was found — [IQVIA fact sheet](https://www.iqvia.com/locations/united-states/library/fact-sheets/payerset-data-solutions-an-iqvia-data-marketplace-partnership)
- **AI/MCP:**
  - Authenticated remote MCP at `mcp.tpi.payerset.com/mcp` with per-user OAuth, documented for Claude Team/Enterprise, ChatGPT, Gemini and Microsoft 365 Copilot (reviewed Aug 30, 2026). It is available only to licensed customers ("What your organization receives after purchase") — [Payerset docs: Claude connector](https://github.com/payerset/docs/blob/main/payerset-mcp-and-ai-connectors/claude-anthropic.md)
  - An AI research assistant for health systems launched October 1, 2026 — [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/payerset-launches-ai-powered-research-assistant-turn-price-transparency)
- **Thought leadership:** the "Price Transparency Project" (June 2, 2026) and the 2026 Price Transparency Field Guide — [Payerset](https://payerset.com/post/introducing-the-price-transparency-project/)
- **Developer experience:** Kin Score 24.8, access clarity 5.3 — [API Evangelist](https://github.com/api-evangelist/payerset)

#### Gigasheet (Reston, VA area; pivoted from a general big-data spreadsheet to "AI-native healthcare intelligence")
- **Coverage claimed:** "150 billion+ negotiated rates" from payer and hospital MRFs, "parsed, normalized, scored", refreshed continuously — [Gigasheet bulk data](https://www.gigasheet.com/products/bulk-data); [Gigasheet API](https://www.gigasheet.com/api)
- **Delivery:** API with pre-enriched market benchmarks and Provider Rate Scores; bulk delivery to bucket, warehouse (Snowflake, S3, BigQuery) or flat files; interactive spreadsheet UI — [Gigasheet API](https://www.gigasheet.com/api); [Provider Rate Scores](https://gigasheet.com/post/provider-rate-scores-healthcare-price-comparison)
- **Pricing:** enterprise annual subscriptions priced on "data coverage, products, delivery methods, and licensing requirements". No public API price — [Gigasheet pricing](https://www.gigasheet.com/pricing)
- **Funding:** $7M Series A in June 2022. Total is about $8.8M-$9.0M across 2 rounds, and Latka estimates 2024 revenue at $3.2M. No 2026 round found — [Latka](https://getlatka.com/companies/gigasheet#competitors); [Tracxn](https://tracxn.com/d/companies/gigasheet/__7XEUl_hq-3Vyg88JIjoRZVmUD6X2FeJcOWmi7NYYw74)
- **Developer experience:** Kin Score 22.0; agent readiness 3.0 ("human-only"); docs on readme.io — [API Evangelist](https://github.com/api-evangelist/gigasheet)
- **Positioning:** markets directly against Clarify Health — [Gigasheet vs Clarify](https://gigasheet.com/popular-tools/clarify-health-alternative)

#### Trilliant Health (Brentwood, TN): free hospital data as a lead magnet
- **Oria:** a free AI chatbot over hospital price transparency data, launched October 2025 — [Business Wire](https://www.businesswire.com/news/home/20251016240194/en/Introducing-Oria-Trilliant-Healths-New-AI-Chatbot-Makes-Hospital-Price-Transparency-Data-Freely-Accessible)
- **Dataset:** expanded to 5,000+ hospitals in all 50 states. By July 2026 the free dataset held 7.2B+ negotiated rates (2.04 TB DuckDB data lake), and Trilliant reported 90.3% of hospital MRFs conform to the CMS 3.0 schema — [Business Wire, Jul 14 2026](https://www.businesswire.com/news/home/20260714227982/en/Trilliant-Health-Finds-90.3-of-Hospital-Price-Transparency-Files-Meet-the-CMS-3.0-Standard); [Trilliant free database](https://www.trillianthealth.com/press/free-database-to-compare-hospital-prices-at-scale)
- **Premium tier:** a premium "Oria AI Strategist" (September 2026) runs on Trilliant claims and provider data. Hospital price transparency data stays free in "Oria Lite" — [Business Wire, Sep 24 2026](https://secure.businesswire.com/news/home/20260924350947/en/Trilliant-Health-Launches-Oria-an-AI-Strategist-That-Answers-the-Most-Pressing-Questions-in-Healthcare)
- **Access terms:**
  - The vendor's own pages conflict on whether bulk download or API access exists — [Trilliant data directory docs](https://oria-data.trillianthealth.com/docs)
  - A researcher's July 2026 notes document a "Full Data Download" of 79.6 GB (zip, DuckLake format) behind a free login. The ToS forbids scripted scraping and **forbids redistributing rate data derived from the files**, and requires attribution — [mufflyt/hpt_prices_public docs](https://github.com/mufflyt/hpt_prices_public/blob/main/docs/trilliant_download.md)
  - Trilliant retired its Provider Directory API on July 24, 2025. That data moved to Oria and the Databricks Marketplace — [Trilliant press](https://www.trillianthealth.com/press/trilliant-health-announces-open-access-to-its-national-provider-directory)
- **Payer data:** Trilliant launched health-plan (TiC) price transparency analytics in March 2023 — [Business Wire](https://businesswire.com/news/home/20230327005157/en/Trilliant-Health-Announces-Release-of-Health-Plan-Price-Transparency-Analytics-Enabling-Unique-Insights-Into-Total-Cost-of-Care-and-Inaugurating-an-Era-of-Value-Based-Competition)

#### Clarify Health (SoftBank-backed)
- "Rates IQ" suite for payers and providers. Says it enriches "~1.5 petabytes" of price data with claims covering "300M+ annual lives" — [Clarify white paper](https://clarifyhealth.com/wp-content/uploads/2025/12/white-paper-clarify-price-transparency-2.pdf); [Clarify](https://clarifyhealth.com/resource-source/price-transparency-explanation)
- SaaS analytics only, with no public developer API. An API Evangelist profile states Clarify acquired Loyal Health in 2026, which was not independently verified — [API Evangelist](https://github.com/api-evangelist/clarify-health)

#### H1 / Ribbon Health (H1 acquired Ribbon)
- **API:** the Ribbon API at api.ribbonhealth.com has 75 v1 operations plus a newer 7-operation location-first "Price Transparency v2" (prices scoped to a facility). H1 tells new integrations to prefer v2. Auth is a bearer API key; access is request-demo gated; no pricing, sandbox or SDK is published — [API Evangelist H1 profile](https://github.com/api-evangelist/h1); [API Evangelist Ribbon profile](https://github.com/api-evangelist/ribbon-health)
- **Endpoints:** search provider-negotiated rates by insurer and procedure, optionally filtered by geography — [Ribbon docs](https://ribbon.readme.io/docs/overview-of-price-transparency)
- **Developer experience:** Kin Score 56.6 for Ribbon, the highest of the set, driven by OpenAPI quality and a status page — [API Evangelist](https://github.com/api-evangelist/ribbon-health)
- **Gap:** no announcement or launch date was found for v2 — [Ribbon changelog](https://ribbon.readme.io/changelog/july-2023-features-roundup)

#### Navigation, benefits and payments incumbents (price data as an input)
- **Zelis:**
  - Acquired Sapphire Digital (price transparency and consumer navigation) in 2021 — [Business Wire](https://www.businesswire.com/news/home/20211019005802/en/Zelis-Completes-Acquisition-of-Sapphire-Digital)
  - Sells "Price Transparency + TiC" compliance to payers — [Zelis](https://www.zelis.com/solutions/price-transparency/). It ran a May 2026 webinar on TiC 2.0 — [Zelis](https://www.zelis.com/webinars/tic-2-0-and-the-no-surprises-act-what-payers-need-to-know/)
  - Serves 725+ payers and runs a partner API marketplace with OAuth2 — [API Evangelist](https://github.com/api-evangelist/zelis)
- **Garner Health:**
  - $118M Series D at a $1.35B valuation (February 2026) — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/care-navigation-startup-garner-health-scores-118m-series-d-135b-valuation)
  - $100M Series E led by Index at a $2.74B valuation (late May 2026) — [Fierce Healthcare](https://fiercehealthcare.com/finance/care-navigation-startup-garner-health-banks-100m-series-e-274b-valuation); [HIT Consultant](https://hitconsultant.net/2026/05/29/garner-health-raises-100m-series-e/)
  - About $200M gross ARR per Dealroom — [Dealroom](https://dealroom.co/news/130061-garner-health-closes-100m-series-e-at-2-74b-valuation/)
  - Its core is provider quality ranking (60B+ records, 320M+ patients), not price data. It has an OAuth2 provider-recommendation API — [API Evangelist](https://github.com/api-evangelist/garner-health)
- **Sidecar Health:**
  - A cash-price-centric insurer: $125M Series C (unicorn) — [MobiHealthNews](https://mobihealthnews.com/news/self-pay-insurtech-startup-sidecar-health-hits-unicorn-status-125m-series-c); $165M in June 2024 — [HIT Consultant](https://hitconsultant.net/2024/06/27/sidecar-health-secures-165m-to-disrupt-employer-sponsored-healthcare)
  - Publishes no public developer API — [API Evangelist](https://github.com/api-evangelist/sidecar-health)
- **Castlight Health:**
  - Acquired by Vera Whole Health at $2.05/share (completed February 2022). The combined company became apree health — [Mergr](https://mergr.com/transaction/apree-health-acquires-castlight-health)
  - Carrum Health *partnered* with apree in June 2023. This was a partnership, not an acquisition — [MobiHealthNews](https://www.mobihealthnews.com/news/employer-focused-carrum-health-partners-care-navigation-company-apree-health)
- **Kyruus Health:** RevSpring (Frazier Healthcare) agreed to acquire it in September 2025, with closing expected in Q4 2025. Kyruus covers 500,000+ providers, 1,400 hospitals and 100 health plan brands — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/revspring-set-buy-kyruus-health-combine-provider-search-scheduling-and-payment); [HLTH](https://hlth.com/insights/news/revspring-to-acquire-kyruus-health-unifying-care-access-and-payment-solutions-2025-09-24)
- **MDsave:** now operates as Tendo Care Connect — [CB Insights](https://www.cbinsights.com/compare/mdsave-vs-turquoise-health). Tendo (Lux Capital, $50M Series B) offers no public developer API — [API Evangelist](https://github.com/api-evangelist/tendo)
- **FAIR Health:**
  - Licenses claims-based charge and allowed benchmarks from 2B+ claim records a year to payers, for out-of-network adjudication, UCR and fee schedules — [FAIR Health payors](https://www.fairhealth.org/who-we-serve/payors)
  - The FH Fee Estimator is limited to small practices (fewer than 5 licensed professionals). Other uses require a sales license — [FH Fee Estimator](https://fhonline.fairhealth.org/how-it-works)
  - No FAIR Health product built on TiC data was found.
- **Definitive Healthcare:** no negotiated-rate or price transparency product was found in search — [Definitive pricing page](https://www.definitivehc.com:443/pricing)
- **Komodo Health:** no price transparency product found. Its developer surface is an SDK, CLI and first-party MCP server over a per-customer Snowflake warehouse — [API Evangelist](https://github.com/api-evangelist/komodo-health)
- **Truveta:** no public API — [API Evangelist](https://github.com/api-evangelist/truveta)
- **Innovaccer:** published an open "Healthcare Model Context Protocol (HMCP)". No price transparency product found — [API Evangelist](https://github.com/api-evangelist/innovaccer)

#### 2024-2026 micro-entrants, AI-native and self-serve players
- **PayerPrice (payerprice.com):** negotiated-rates API with "100 free searches, no credit card", then usage-based plans. It also sells a Snowflake data share priced by scope (consumer pays only compute), offers a flat-rate statewide product, and has an MCP custom connector — [PayerPrice API](https://payerprice.com/solutions/api); [PayerPrice Snowflake](https://payerprice.com/solutions/snowflake); [PayerPrice developers](https://payerprice.com/developers)
- **PayerBenchmark (payerbenchmark.com):** "Negotiated Rates API for Every Major Payer". Free Starter plan with 1,000 calls/month and "no feature gating"; refreshed monthly from payer MRFs (Cigna, Aetna, UHC). This is vendor marketing — [PayerBenchmark](https://payerbenchmark.com/)
- **ClearCost API:** free tier of 100 queries/month with no card. Its pages conflict on coverage (14 states vs. all 50 states with four major payers); updated quarterly — [ClearCost API](https://clearcostapi.com/); [ClearCost alt site](https://clearcost-api-site.vercel.app/)
- **PriceTransparency.io:** self-serve hospital negotiated rates, billing codes and compliance scores via a public REST API. Free tier plus $299 per hospital report. Positions against Turquoise's "quote-only enterprise contract" — [PriceTransparency vs Turquoise](https://pricetransparency.io/vs/turquoise-health); [API docs](https://pricetransparency.io/docs/api)
- **SumHealth:** hospital pricing API covering "1,500+ hospitals", a free consumer tool, and contingency-fee bill negotiation — [Elion listing](https://elion.health/products/sumhealth); [SumHealth API page](https://www.sumhealth.org/hospital-pricing-api)
- **Medlyze:** data-as-a-service cloud database of in-network and allowed-amount rates by EIN/NPI. Crunchbase is the only source found — [Crunchbase](https://crunchbase.com/organization/medlyze-technologies-llc)
- **Medprice AI (founded 2024):** hospital pricing for 3,100+ hospitals through an LLM interface and an MCP endpoint, with docs as `llms.txt` — [API Evangelist](https://github.com/api-evangelist/medprice-ai); [Glama](https://glama.ai/mcp/connectors/io.github.medprice-ai/mcp-medprice-ai)
- **MedRates (medrates.fyi):** hosted MCP at mcp.medrates.fyi for hospital prices and negotiated rates. Listings conflict on auth (none vs. sign-in vs. API key) — [MCPBundles](https://www.mcpbundles.com/skills/medrates-fyi-mcp); [Glama](https://glama.ai/mcp/connectors/fyi.medrates/mcp)
- **Loa Care:** hosted MCP (OAuth when needed) built on 6,000+ hospital MRFs, plus an API partnership program, a downloadable benchmark dataset, and an official MCP Registry listing — [GitHub aanari/loacare-healthcare-pricing](https://github.com/aanari/loacare-healthcare-pricing)
- **CostKits:** hosted MCP with "no API key, no signup". It powers a CostKits app in ChatGPT and is listed in the MCP Registry, Smithery and Glama. Covers procedure estimates, out-of-pocket math and prior-auth rules — [GitHub costkits/costkits-mcp](https://github.com/costkits/costkits-mcp)
- **Pipeworx hospital-prices:** keyless MCP over hospital MRFs. Only the CMS 70 shoppable services and MS-DRGs are kept. Each rate carries `dollar_available` (algorithm/percentage rates are returned as text, never invented), along with `data_as_of` and explicit coverage status per hospital — [GitHub pipeworx-io/mcp-hospital-prices](https://github.com/pipeworx-io/mcp-hospital-prices)
- **clear-pricer-mcp:** MIT-licensed demo MCP over versioned Parquet for three Chicago hospitals. It returns row-level provenance (source file SHA-256, effective date) — [GitHub](https://github.com/tjromack/clear-pricer-mcp)
- **Apify scrapers:** multiple hospital-MRF scraper actors from $3.00 per 1,000 results — [Apify](https://apify.com/crawlerbros/turquoise-health-scraper/api)
- **GitHub activity:** the `price-transparency` topic lists 81 repos as of December 2026, many created in late 2026 (Rust parsers and validators, consumer search engines, bill checkers) — [GitHub topic](https://github.com/topics/price-transparency)

### Competitor summary matrix (synthesized from the findings above)

| Player | Data | Delivery | Buyers | Pricing (public?) | Funding/size | Self-serve / free tier | MCP |
|---|---|---|---|---|---|---|---|
| Turquoise | Hospital + payer + claims + Medicare; 14k+ providers, 80+ payers (API) | Web app, REST API (OpenAPI 3.1), SDKs (Py/TS/C#), MRF generation | Providers, payers, employers, life sciences, navigation | Quote-only; free consumer tools | ~$95-100M raised; Series C $40M (Mar 2026) | Demo creds only; prod via sales | Yes (Public Preview, OAuth) |
| Serif | Payer TiC (200+ payers, 600+ networks) + hospital | Signal web app, REST APIs, extracts | 250+ orgs | Was $1k/mo+ (old); now contact | YC W22; SEVA minority (Aug 2026) | No | Reported (third-party verified) |
| Payerset | All TiC + hospital since 2022, quarterly; claims-linked | Web platform, Data Lake API, Parquet, AWS Marketplace, IQVIA marketplace | Health systems, payers, consultants, health tech | Contract-based | Not found | No | Yes (licensed customers only) |
| Gigasheet | 150B+ rates, hospital + payer | Spreadsheet UI, API, bulk to S3/Snowflake/BigQuery | Providers, payers, self-insured, medtech | Quote-only annual | ~$9M raised (2022) | No | Partial/documented |
| Trilliant | 5,000+ hospitals, 7.2B rates (hospital only free) | Oria chatbot, 79.6 GB DuckLake download | Health systems (upsell) | Free (Lite); premium AI Strategist | Private | Free login; no redistribution | No |
| H1/Ribbon | Negotiated rates, provider directory, eligibility | REST API v1/v2 | Health plans, navigation, digital health | Not published | H1 private | No (demo) | No |
| PayerPrice | Payer negotiated rates | API, Snowflake share, MCP | Health tech, providers | 100 free searches; usage-based | Unknown | Yes | Yes |
| PayerBenchmark | Major-payer MRFs, monthly | API | Developers | Free 1,000 calls/mo | Unknown | Yes | Not found |
| RateCommons | TiC: Cigna, Aetna, BCBS, Anthem (UHC in progress) | Parquet on HF, free API, MCP, consumer page | Anyone (CC BY 4.0) | Free | Volunteer/open | Yes | Yes (no key) |

### Inferences
- The leader's moat is moving away from "we parsed the files" toward contracts, claims linkage, eligibility-based personalized estimates and payments workflows. This is shown by Turquoise's Series C positioning, its BAA-gated personalized estimates and Payerset's claims linkage. A pure "clean MRF data via API" play will compete with commoditizing free and open sources (Trilliant hospital data, RateCommons TiC data, CMS-mandated simplification of TiC files) unless it differentiates on DX, licensing, history or AI interfaces.
- Every enterprise vendor gates production API access behind sales. Every self-serve vendor found is small, unfunded or unverified, and has thin coverage. The "Stripe/Twilio-style" middle (credible coverage, transparent pricing, instant keys) appears unoccupied.
- By December 2026, MCP is table stakes: Turquoise, Payerset, PayerPrice and at least six micro-entrants have MCP servers. But the enterprise MCPs are licensed-customer-only, and the free MCPs have narrow coverage. A free or low-cost MCP with broad, provenance-rich coverage would stand out.

### Gaps
- No pricing figures were found for any enterprise contract (Turquoise, Serif, Payerset, Gigasheet, Clarify). The only historical public figure is Serif's "from $1,000/month" (an old blog post).
- Payerset's funding, headcount and customer counts were not found; search budget ran out.
- No customer counts or named customers were found for Turquoise in 2026 coverage.
- Healthcare Bluebook (2026 status), HealthJoy, Centivo, Curative, Milliman, Mphasis and MDsave/Tendo deal terms were not researched. MDsave's sale price (a $150M figure appeared in a search snippet) is unverified.
- Not verified: Clarify's 2026 Loyal Health acquisition, the Ribbon/H1 Price Transparency v2 launch date, the PayerBenchmark and ClearCost operators, and Medlyze's scale.

---

## 2. Nonprofit, open data and government efforts (PRA, DoltHub, HCCI, Peterson-KFF, RAND, Georgetown, CMS tools, state APCDs and state sites)

### Takeaway
Free, public price data is abundant but fragmented, and is mostly hospital-only. It is either restrictively licensed (Trilliant, Turquoise research DUA, PRA ToS, RAND), stale (DoltHub's last major snapshot was Q3 2023), or limited to consumer web UIs (PRA finder, HCCI HealthPrices.org, state APCD sites).

CMS has not announced a centralized repository or national price comparison tool for MRFs. Instead, the October 2026 TiC final rule makes payer files smaller, network-level, quarterly and easier to discover. That lowers the cost of aggregation for everyone, including new entrants and open projects.

RateCommons, a CC BY 4.0 open TiC dataset with a free API and MCP, is the most direct open-data competitor to a developer API.

### Cited Findings
- **PatientRightsAdvocate.org (PRA):**
  - The 8th annual compliance report (September 2026) reviewed 2,000 hospitals and found 49.4% fully compliant, up from 21.1% in the prior report. Only 360 of 988 compliant hospitals posted dollar prices for at least half of items — [PRA report](https://www.patientrightsadvocate.org/eighth-annual-hospital-price-transparency-compliance-report-september-2026); [Healthcare Dive](https://www.healthcaredive.com/news/hospital-compliance-price-transparency-regulations-pra-report/830087/)
  - The toolkit says 91% of hospitals are not "price-sufficient" — [PRA toolkit](https://www.patientrightsadvocate.org/eighth-report-toolkit)
  - PRA runs a free Hospital Price Files Finder for about 6,000 hospitals, plus state finders (e.g. Colorado, NYC). Raw and converted files are posted at hospitalpricingfiles.org — [PRA finder](https://www.patientrightsadvocate.org/blog/hospitalpricefilesfinder); [PRA Feb 2024 report](https://www.patientrightsadvocate.org/s/Feb-2024-PRA-Compliance-Report-FINAL.pdf); [Colorado finder](https://coloradohospitalpricefinder.patientrightsadvocate.org/)
  - No developer API was found, and use is governed by PRA's Terms of Service.
- **DoltHub:**
  - Ran four hospital price bounties and one insurance bounty from 2020 to 2023 (e.g. a $15,000 bounty in 2022). The hospital snapshots date from Q1 2021, Q2 2021, Q2 2022 and Q3 2023 — [DoltHub 2025 state of HPT data](https://dolthub.com/blog/2025-01-28-state-of-hospital-price-transparency-data); [DoltHub $15k bounty](https://dolthub.com/blog/2022-02-18-hospital-price-transparency-v3-announcement)
  - Analyses covered 300M+ prices from about 1,800 hospitals. The data is clonable with version history (`dolt clone dolthub/hospital-price-transparency`). No currently open bounty was found — [DoltHub](https://dolthub.com/blog/2023-06-28-how-not-to-hpt)
- **Open git archive:** nathansutton/hospital-price-transparency is an MIT-licensed "self-healing" git-scraping archive of 5,000+ hospitals across 50 states. Its stated motivation is that hospital files are ephemeral and "there's no official archive" — [GitHub](https://github.com/nathansutton/hospital-price-transparency)
- **RateCommons (open, November 2026 status):**
  - A free, deduplicated TiC dataset licensed CC BY 4.0. Complete for Cigna, Aetna (about 6,200 networks), Anthem (14 states) and many Blue plans; UHC is in progress — [GitHub Harshu-Pande/ratecommons](https://github.com/Harshu-Pande/ratecommons)
  - Delivery: Parquet on Hugging Face, a free REST API (`POST /api/tool/<name>`), a keyless MCP connector with 15 tools (incl. `run_sql`, `medicare_rate`, `rank_providers`), and a patient price checker.
  - Change history is stored as valid_from/valid_to. CPT descriptor text is withheld because of AMA copyright.
  - It runs entirely on free services (GitHub Actions, Hugging Face, Kaggle, Cloudflare) (same source).
- **Health Care Cost Institute (HCCI):**
  - Published "Leveraging Transparency in Coverage (TiC) Data for Health Care Price Analysis" (May 7, 2026) — [HCCI](https://healthcostinstitute.org/all-hcci-reports/leveraging-transparency-in-coverage-tic-data-for-health-care-price-analysis/)
  - Launched Health Cost Landscape (April 2026) covering 269 metros in 45 states, with a Cost Burden Index — [HCCI brief](https://healthcostinstitute.org/wp-content/uploads/2026/04/HCL-Overview-Brief.pdf)
  - Runs HealthPrices.org, a free consumer tool. An API was claimed by a third party but not confirmed — [IntuitionLabs](https://intuitionlabs.ai/software/revenue-cycle-analytics-performance/price-transparency-reporting/healthprices-org)
- **Peterson-KFF Health System Tracker:** documents that hospital files are inconsistently formatted, contain implausible values and lack standardization, which limits use by insurers, employers and consumers — [Peterson-KFF](https://www.healthsystemtracker.org/brief/challenges-with-effective-price-transparency-analyses/); [KFF](https://www.kff.org/health-costs/analysis-hospital-price-transparency-data-lacks-standardization-limiting-its-use-to-insurers-employers-and-consumers/)
- **RAND:**
  - Round 5 used APCD and employer claims (not MRFs): $77.4B spending, 4,000+ hospitals, 12 state APCDs. Commercial prices were about 2.5× Medicare — [RAND](https://www.rand.org/health/projects/hospital-pricing.html)
  - Round 6 is underway, with expanded geography and data sources; no results were published as of the search — [RAND Round 6 FAQ](https://www.rand.org/health/projects/hospital-pricing/round6/faq.html)
- **Georgetown CHIR:** notes TiC data lack negotiated rates for Medicare Advantage and Medicaid managed care — [Georgetown CHIR](https://chir.georgetown.edu/?p=8347)
- **Research on TiC reliability:**
  - A Health Affairs Forefront piece (November 2026) says TiC data often contain incomplete or implausible rates but are the first public negotiated-rate source. Claims data, by contrast, are licensed at "relatively high fees" with sharing limits — [Health Affairs](https://www.healthaffairs.org/doi/full/10.1377/forefront.20261029.388798)
  - Georgia's APCD found only 7.27% of claims could be matched to provider-specific TiC rates — [Georgia APCD](https://apcd.georgia.gov/node/966)
  - The University of Minnesota MSI is building a "national medical price repository" — [UMN MSI](https://msi.umn.edu/msi-research/msi-research-spotlights/creating-national-medical-price-repository)
- **Employer coalitions:** the Purchaser Business Group on Health published "Leveraging Health Care Price Transparency" (April 2026) and a "Transparent Data Framework" (August 2025). These are guidance documents, not a data product — [PBGH 2026](https://www.pbgh.org/wp-content/uploads/2026/04/Leveraging-Health-Care-Price-Transparency-Final-April-2026.pdf); [PBGH 2025](https://www.pbgh.org/wp-content/uploads/2025/08/Creating-a-Transparent-Data-Framework-2025.pdf)
- **CMS tools and rules:**
  - The TiC final rule (CMS-9882-F) was announced October 5, 2026 and published October 6. It moves to one In-network Rate File per *network* instead of per plan, quarterly instead of monthly updates, and a single standardized format. It adds a root-level text file listing file locations and a "Price Transparency" footer link, new taxonomy and utilization files, aggregated allowed-amount files (claims threshold 20→11), and file attestations — [CMS fact sheet](https://www.cms.gov/newsroom/fact-sheets/transparency-coverage-final-rules-cms-9882-f); [HHS fact sheet](https://www.hhs.gov/press-room/fact-sheet-cms-finalizes-healthcare-price-transparency-rules.html); [Federal Register](https://www.federalregister.gov/documents/2026/10/06/2026-20447/transparency-in-coverage)
  - Prescription drug file timeline: schema development begins November 2026, finalized around May 2027, with publication starting December 2027 and monthly thereafter — [AJMC](https://www.ajmc.com/view/cms-moves-tic-reporting-to-quarterly-sets-drug-file-timeline)
  - Effective and applicability dates differ across secondary sources (December 7, 2026 vs. about 5 months after publication) — [CMS fact sheet](https://www.cms.gov/newsroom/fact-sheets/transparency-coverage-final-rules-cms-9882-f)
  - CMS states it "does not have an available list of vendors" for price estimator tools — [CMS HPT FAQ](https://www.cms.gov/files/document/hospital-price-transparency-frequently-asked-questions.pdf)
  - CMS publishes schemas, templates and a validator on GitHub — [CMSgov/hospital-price-transparency](https://github.com/CMSgov/hospital-price-transparency). An HPT enforcement dataset is on data.gov — [data.gov](https://catalog.data.gov/dataset/hospital-price-transparency-enforcement-activities-and-outcomes)
  - No CMS proposal for a centralized national MRF repository or federal price comparison tool was found. The closest precedent is the 2022 National Directory RFI, which was for provider directories, not prices — [Federal Register RFI](https://www.federalregister.gov/documents/2022/10/07/2022-21904/request-for-information-national-directory-of-healthcare-providers-and-services)
  - The CMS Health Tech Ecosystem added "Price Transparency" as a pledge use case at its one-year mark (around July 2026) — [CMS interoperability framework](https://www.cms.gov/initiatives/health-technology-ecosystem/overview/interoperability-framework); [nurse.org](https://nurse.org/news/nurse-cms-health-tech-ecosystem-one-year/). Turquoise signed this pledge — [Turquoise](https://turquoise.health/resources/blog/weve-signed-cms-health-tech-ecosystem-stakeholder-pledge-heres-what-that-means)
- **Legislation:** H.R. 9393, the Lower Costs, More Transparency Act of 2026, was introduced June 23, 2026 and reported out of House Energy & Commerce in July 2026 (42-0 or 45-0 depending on source). It would codify price transparency for hospitals, labs, imaging, ASCs, plans and PBMs — [govinfo](https://www.govinfo.gov/content/pkg/BILLS-119hr9393ih/xhtml/BILLS-119hr9393ih.html); [AHA summary](https://www.aha.org/system/files/media/file/2026/09/summary-of-house-and-senate-healthcare-price-transparency-legislation.pdf)
- **States:**
  - 24-25 states operate APCDs — [NAIC brief](https://content.naic.org/sites/default/files/hcam-drafting-group-5-draft-brief.docx); [Health Affairs](https://www.healthaffairs.org/do/10.1377/forefront.20260105.797041/full/)
  - Self-funded ERISA plans cannot be compelled to submit data (same sources).
  - Indiana Health Prices (formerly the Indiana APCD) is expanding to prescriptions and hospital cash prices — [Indiana](https://www.in.gov/idoi/apcd)
  - Washington's WA-APCD has a consumer shopping site — [WA HCA](https://www.hca.wa.gov/about-hca/data-and-reports/washington-state-all-payer-claims-database-wa-apcd)
  - Colorado's APCD has 2.3B+ records. Colorado launched a hospital price comparison site (October 2024) built with third parties from MRFs — [Becker's Payer](https://www.beckerspayer.com/policy-updates/colorado-puts-healthcare-price-transparency-to-the-test/)
  - California HPD (Health Care Payments Data) — [HCAI](https://oshpd.ca.gov/hpd)
  - Rhode Island sells paid APCD extracts — [RI DOH](https://health.ri.gov/sites/g/files/xkgbur1006/files/2025-01/apcd-products-prices.pdf)

### Inferences
- The open/free tier of the market is crowded for *hospital* data: Trilliant (free, 5,000+ hospitals), PRA (6,000 hospitals' files), git archives and many MCP hobby projects. A new entrant should not expect to charge for basic hospital rate lookups.
- Licensing is a real differentiator. Trilliant prohibits redistribution of derived rates, Turquoise's research set is non-commercial, and PRA and RAND are ToS-restricted. RateCommons (CC BY 4.0) is the main permissive exception, and it covers only payer TiC data with partial UHC coverage. An entrant offering commercially usable, redistributable data with clear terms would fill a real gap.
- CMS's October 2026 rule (network-level, quarterly, text-file discovery) should cut the size of TiC data and the cost of crawling it. That erodes the "we can handle petabytes" moat of incumbents and helps lean new entrants. The rule's applicability dates in 2027 imply a transition window during which vendors must handle both old and new formats.
- No federal centralized repository exists, and no CMS consumer price comparison tool for commercial rates was found. The "national index" role is open, and nonprofits (PRA, RateCommons, DoltHub historically) partially occupy it.

### Gaps
- Details on CompareMaine, NH HealthCost and the 2026 status of Colorado's and Washington's tools were not retrieved; search budget ran out.
- Peterson-KFF 2026-specific tools were not found.
- It is unconfirmed whether HCCI's HealthPrices.org has a public API.
- The full PRA 8th report methodology was not read.
- The Massachusetts HB 1382 detail comes from a search summary and needs primary verification.

---

## 3. Big tech and platform entrants (Google, Amazon, Microsoft, Epic, Oracle, UnitedHealth/Optum, Elevance, Cigna/Evernorth)

### Takeaway
As of December 2026, no evidence was found that Google, Amazon or Microsoft has launched a consumer medical price comparison product or a price transparency data API.

The platform moves are in **drug pricing**, not medical negotiated rates. In October 2026 Epic launched a prescription price transparency marketplace and tool. Optum Rx's PriceEdge reaches 14M members, and Optum Rx moved to a flat service fee model in 2026.

Payers' public developer surfaces are CMS-mandated FHIR APIs (Patient Access, Provider Directory, Formulary). None found exposes negotiated rates via API beyond the required MRFs and member cost tools.

### Cited Findings
- **Epic:**
  - Launched a prescription price transparency tool and marketplace (October 2026) that lets clinicians and patients compare drug costs by pharmacy, with or without insurance, before the prescription is sent — [Healthcare IT News](https://www.healthcareitnews.com/news/epic-launches-new-prescription-marketplace-price-transparency-tool); [TechTarget](https://www.techtarget.com/searchhealthit/news/366652184/Epic-unveils-drug-price-transparency-tool-to-compare-pharmacy-costs)
  - Commentators note it creates a route for drugmakers and pharmacies to reach cash-paying patients — [eMarketer](https://www.emarketer.com/content/drugmakers--pharmacies-gain-new-route-cash-paying-patients-through-epic-s-rx-price-tool)
  - Epic's MyChart estimates combine hospital and professional charges — [Epic](https://www.epic.com/software/patient-financial-experience/). Bon Secours Mercy produces estimates for 3,000+ procedures from Epic historical data plus patient insurance — [Epic newsroom](https://epic.com/epic/post/price-estimates-epic-offer-patients-peace-mind)
- **UnitedHealth/Optum:**
  - Optum Rx's PriceEdge (cash vs. insurance generic price comparison) reaches 14M members, per an April 21, 2026 investor call. It is part of a "15-part Transparency Guarantee" — [Nasdaq/Zacks](https://www.nasdaq.com/articles/will-unitedhealths-new-optum-rx-model-boost-pbm-pricing-transparency)
  - Optum Rx is moving to a flat service fee model with a "Price Wise" all-in price display (May 2026) — [Managed Healthcare Executive](https://www.managedhealthcareexecutive.com/view/optum-rx-to-transition-to-flat-service-fee-model)
  - Optum's developer platform publishes 59 OpenAPI documents (eligibility, claims, prior auth, etc.) with a free sandbox. Its only price-related API found is Average Sales Price — [API Evangelist](https://github.com/api-evangelist/optum)
  - A Health Affairs study found UnitedHealthcare pays Optum-affiliated providers more than non-Optum providers — [Health Affairs](https://www.healthaffairs.org/doi/abs/10.1377/hlthaff.2025.00155)
- **Elevance, Cigna and Oracle:**
  - Elevance's entire public API surface is CMS-mandated FHIR (Patient Access, Provider Directory, Formulary). It has no OpenAPI, SDK or pricing — [API Evangelist](https://github.com/api-evangelist/elevance-health)
  - Cigna's developer portal is likewise FHIR (Patient Access, Provider Directory, Formulary, Provider Access) — [API Evangelist](https://github.com/api-evangelist/cigna)
  - Oracle Health's public surface is FHIR R4. No price API was found — [API Evangelist](https://github.com/api-evangelist/oracle-health)
- **Big tech:**
  - A search found no Google, Amazon or Microsoft consumer healthcare price comparison tool. Amazon's consumer health offering is an AI assistant plus One Medical — [enhancedhuman (weak source)](https://enhancedhuman.vercel.app/learn/articles/ai-health-assistants-tested)
  - Microsoft "Copilot Health" was reportedly in a waitlist phase (same weak source).
  - Snowflake and Databricks provide *reference architectures and accelerators* for ingesting TiC files. They do not offer first-party data products — [Snowflake reference architecture](https://developers.snowflake.com/wp-content/uploads/2023/08/Pricing-Transparency-Solution-Reference-Architecture.pdf); [Databricks accelerator](https://databricks.com/solutions/accelerators/price-transparency-data); [Databricks hls-payer-mrf-sparkstreaming on GitHub](https://github.com/topics/price-transparency)
- **LLM platforms as distribution:** Anthropic's Claude connector directory lists Turquoise's connector — [Claude](https://claude.com/marketplace/connectors/turquoise). Payerset documents connectors for Claude, ChatGPT, Gemini and Microsoft 365 Copilot — [Payerset docs](https://github.com/payerset/docs/blob/main/payerset-mcp-and-ai-connectors/claude-anthropic.md). CostKits runs as an app inside ChatGPT — [GitHub](https://github.com/costkits/costkits-mcp)

### Inferences
- The biggest near-term "platform" threat is not big tech building a price database. It is EHRs (Epic) and PBMs/payers (Optum) owning the point-of-care and member price display, starting with drugs. The December 2027 TiC prescription drug file could pull these players further into drug price data.
- LLM assistants (Claude, ChatGPT, Gemini, Copilot) are becoming a distribution channel. Price data vendors are racing to be the connector consumers and analysts reach through them. This is a channel a new entrant can use cheaply.
- Since no hyperscaler sells a curated price dataset, marketplace listings (Snowflake, Databricks, AWS Data Exchange) are a viable distribution channel rather than a competitor. Payerset (AWS, IQVIA) and PayerPrice (Snowflake) already use them.

### Gaps
- No primary-source search was done on Google Cloud, AWS HealthLake, Azure or Amazon One Medical price features, or on Cigna/Evernorth and Elevance consumer price shopping changes in 2026; search budget ran out.
- No evidence was found either way on Oracle Health consumer pricing.

---

## 4. Developer experience of existing APIs (docs, self-serve signup, free tiers, rate limits, query patterns, normalization, freshness, coverage)

### Takeaway
Developer experience is the weakest dimension across the category.
- **Only Turquoise** ships an OpenAPI 3.1 spec, official multi-language SDKs, a changelog and an MCP server. Even Turquoise requires sales contact for production credentials and publishes no prices.
- **Serif, Payerset and Gigasheet** have thin public artifacts: low API Evangelist access-clarity scores, no SDKs, and demo-gated access.
- **Self-serve free tiers** exist only at small or unverified vendors: PayerPrice at 100 searches, PayerBenchmark at 1,000 calls/month, ClearCost at 100 queries/month, plus free open projects.

Query patterns converge on code (CPT/HCPCS/DRG or bundles) × provider (NPI/TIN/CCN) × payer/network × geography (ZIP radius).

### Cited Findings
- **Comparative API artifact scores** (API Evangelist Kin Score; October-December 2026):

  | Vendor | Kin Score | Rating | Notes | Source |
  |---|---|---|---|---|
  | Optum | 57.0 | strong | Reference point | [API Evangelist](https://github.com/api-evangelist/optum) |
  | Ribbon/H1 | 56.6 | strong | | [API Evangelist](https://github.com/api-evangelist/ribbon-health) |
  | Turquoise | 55.0 | strong | Developer ergonomics 61.3, access clarity 77.6 | [API Evangelist](https://github.com/api-evangelist/turquoise-health) |
  | H1 | 48.3 | developing | | [API Evangelist](https://github.com/api-evangelist/h1) |
  | Garner | 43.6 | developing | | [API Evangelist](https://github.com/api-evangelist/garner-health) |
  | Komodo | 39.4 | developing | | [API Evangelist](https://github.com/api-evangelist/komodo-health) |
  | Serif | 25.1 | emerging | Access clarity 7.9 | [API Evangelist](https://github.com/api-evangelist/serif-health) |
  | Payerset | 24.8 | emerging | Access clarity 5.3 | [API Evangelist](https://github.com/api-evangelist/payerset) |
  | Zelis | 24.5 | emerging | | [API Evangelist](https://github.com/api-evangelist/zelis) |
  | Gigasheet | 22.0 | emerging | Agent readiness 3.0 "human-only" | [API Evangelist](https://github.com/api-evangelist/gigasheet) |
  | Clarify | 21.7 | emerging | | [API Evangelist](https://github.com/api-evangelist/clarify-health) |
  | Medprice AI | 11.6 | emerging | | [API Evangelist](https://github.com/api-evangelist/medprice-ai) |
  | Sidecar | 10.2 | minimal | | [API Evangelist](https://github.com/api-evangelist/sidecar-health) |
  | Kyruus | 8.2 | minimal | | [API Evangelist](https://github.com/api-evangelist/kyruus) |

- **Turquoise query pattern:**
  - Search a Standard Service Package ("MRI Brain"), then `POST /v3/prices/query` with `package_id`, a pricing type (negotiated with `network_id`, or cash) and a location (ZIP).
  - Statistics endpoints give distributions across providers.
  - Package types are `ssp` and `ssp_grouper` (the default). Money values include currency and minor units — [turquoise-api-client README and CHANGELOG](https://github.com/turquoisehealth/turquoise-api-client)
  - The SDK README warns that creating auth handlers per request causes "rate limiting errors" (same source). No numeric rate limits were found publicly.
- **Serif query pattern:** Payer Reimbursements API queries "for individual procedure codes, easily filtered down to by region, tier, payer and site". Docs are at pricing-api.serifhealth.com/docs — [Serif APIs](https://www.serifhealth.com/platform/products/apis)
- **Payerset:**
  - API-key auth. Endpoints for rates, NPI/TIN mapping, billing-code classification and hospital MRF discovery — [API Evangelist](https://github.com/api-evangelist/payerset)
  - Normalization: TIN normalization, EIN-to-NPI linking "using the most common matches across 75 payers", county mapping, place-of-service mapping and a facility flag — [Payerset release notes](https://github.com/payerset/docs/blob/main/using-the-payerset-platform/release-notes.md)
  - Data published under 241 per-payer documentation pages — [GitHub payerset/docs](https://github.com/payerset/docs)
- **H1/Ribbon:** bearer API key with per-account entitlement flags. No published pricing, plans, SDKs, sandbox, changelog or webhooks. New integrations are steered to the location-first v2 price endpoints — [API Evangelist](https://github.com/api-evangelist/h1)
- **Freshness:**
  - Payerset TiC data is quarterly — [Payerset docs](https://github.com/payerset/docs/blob/main/data-lake/payerset-price-transparency-algorithm.md)
  - Serif's payer inventory is updated monthly — [API Evangelist](https://github.com/api-evangelist/serif-health)
  - PayerBenchmark refreshes monthly — [PayerBenchmark](https://payerbenchmark.com/)
  - ClearCost updates quarterly — [ClearCost](https://clearcostapi.com/)
  - Turquoise's research dataset is "irregular" — [Turquoise](https://turquoise.health/resources/blog/price-transparency-data-for-researchers)
  - Gigasheet claims "continuously" — [Gigasheet](https://www.gigasheet.com/products/bulk-data)
- **Coverage claims** (all vendor-reported):
  - Turquoise API: 14,000+ providers, 80+ payers, 250+ networks
  - Serif: 200+ payers, 600+ networks, 350B+ rates/month
  - Gigasheet: 150B+ rates
  - Trilliant: 5,000+ hospitals, 7.2B rates
  - Medprice AI: 3,100+ hospitals
  - SumHealth: 1,500+ hospitals
  - Loa Care: 6,000+ hospital MRFs
  - (Sources as cited in Section 1.)
- **Outlier and quality handling seen in the market:**
  - Payerset filters "ghost rates" — [Fierce](https://www.fiercehealthcare.com/ai-and-machine-learning/payerset-launches-ai-powered-research-assistant-turn-price-transparency)
  - Turquoise publishes payer outlier-rate scoring — [Yahoo News syndication](https://www.yahoo.com/news/articles/national-payers-ok-price-transparency-050000155.html)
  - Pipeworx flags `dollar_available=false` for algorithm or percentage rates and returns explicit "why empty" reasons — [GitHub](https://github.com/pipeworx-io/mcp-hospital-prices)
  - RateCommons keeps raw strings beside integer amounts, flags schema deviations rather than dropping rows, and uses content-hashed IDs — [GitHub](https://github.com/Harshu-Pande/ratecommons)
  - clear-pricer returns per-row file SHA-256 provenance — [GitHub](https://github.com/tjromack/clear-pricer-mcp)
- **AMA CPT licensing constraint:** RateCommons withholds CPT descriptor text because of AMA copyright — [GitHub](https://github.com/Harshu-Pande/ratecommons). Any API that serves CPT descriptions needs an AMA license (inference from the same source).

### Inferences
- The best-in-class pattern to beat is Turquoise's. Below that bar, quality varies widely.
- **Stripe-grade DX would differentiate:** instant API keys, published per-call pricing and rate limits, a sandbox with real data, OpenAPI with examples, SDKs, a changelog, a status page, webhooks for file changes, and an `llms.txt`/MCP server.
- **Normalization features cited in the market:**
  - payer and network name cleaning
  - EIN↔NPI↔CCN crosswalks
  - place-of-service and setting
  - bundling into service packages
  - percentage/algorithm-rate handling
  - provenance and `data_as_of`
  - Medicare benchmarks as a sanity anchor

  These are the checklist an entrant must meet.

### Gaps
- Not found publicly for any vendor: numeric rate limits, SLA or uptime figures, latency figures, or sandbox details. API Evangelist "rate-limits" and "plans" pages exist on apis.io but could not be fetched.
- No independent accuracy benchmark comparing vendors' normalized rates against claims was found. The Health Affairs and Georgia APCD work is general, not vendor-specific.
- No G2/KLAS ratings were retrieved.

---

## 5. Pricing models in the market

### Takeaway
Enterprise vendors use quote-only annual data licenses and SaaS subscriptions scoped by data coverage (payers, markets), product modules, delivery method and use rights. No published contract sizes were found.

Three other models are visible:
- **Usage-based and freemium:** used by new entrants. Free tiers run from 100 to 1,000 calls/month.
- **Per-report:** PriceTransparency.io at $299 per hospital report.
- **Marketplace and data-share:** PayerPrice on Snowflake; Payerset on AWS Marketplace and IQVIA.

Resellers on Apify charge $3-$15 per 1,000 results.

### Cited Findings
- **Quote-only enterprise:**
  - Turquoise: "subscription-based for enterprise clients... Pricing is not publicly disclosed" — [IntuitionLabs](https://intuitionlabs.ai/software/revenue-cycle-analytics-performance/price-transparency-reporting/turquoise-health); life sciences plans "priced and scoped based on the needs of each unique manufacturer" — [Turquoise](https://turquoise.health/plans/life-sciences)
  - Gigasheet: "based on the data coverage, products, delivery methods, and licensing requirements"; "tailored annual subscriptions for interactive analytics, data licensing, and API access" — [Gigasheet pricing](https://www.gigasheet.com/pricing)
  - Serif: "custom pricing based on the solution (Signal platform, APIs, or Data Delivery) and the required level of data access" — [IntuitionLabs PDF](https://intuitionlabs.ai/software/pdfs/serif-health.pdf). Historically "starts at just $1,000 a month" (old blog) — [Serif blog](https://www.serifhealth.com/blog/announcing-our-payer-price-transparency-analytics-portal-api). Also "flat fee per month" row-level access — [LinkedIn](https://www.linkedin.com/company/serif-health)
  - Payerset (AWS Marketplace): "based on the duration and terms of your contract... entitles you to a specified quantity of use" — [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-xtvpjnql5tbgg)
  - FAIR Health: data licensing via sales — [FAIR Health](https://fhonline.fairhealth.org/how-it-works)
- **Freemium and usage-based:**
  - PayerPrice: 100 free searches, then usage-based. The Snowflake share is priced by scope, with no storage cost to the consumer. A flat-rate statewide option exists — [PayerPrice API](https://payerprice.com/solutions/api); [PayerPrice Snowflake](https://payerprice.com/solutions/snowflake)
  - PayerBenchmark: free 1,000 calls/month — [PayerBenchmark](https://payerbenchmark.com/)
  - ClearCost: free 100 queries/month — [ClearCost](https://clearcostapi.com/)
- **Per-report:** PriceTransparency.io charges $299 per hospital report on top of a free tier — [PriceTransparency.io](https://pricetransparency.io/vs/turquoise-health)
- **Per-result resale:** Apify actors charge $15/1,000 (a Turquoise wrapper) and $3/1,000 (MRF scraper) — [Apify](https://apify.com/nabeelbaghoor/healthcare-price-transparency-api); [Apify](https://apify.com/crawlerbros/turquoise-health-scraper/api)
- **Free as lead generation:**
  - Trilliant gives away hospital data (Oria Lite) and upsells a premium AI Strategist — [Business Wire](https://secure.businesswire.com/news/home/20260924350947/en/Trilliant-Health-Launches-Oria-an-AI-Strategist-That-Answers-the-Most-Pressing-Questions-in-Healthcare)
  - Turquoise gives away consumer tools, Instant GFE and the Medicare pricer — [HFMA](https://www.hfma.org/data-and-insights/turquoise-health/)
- **Benchmark for "expensive alternative" data:** claims data are typically licensed at "relatively high fees" with sharing limits — [Health Affairs](https://www.healthaffairs.org/doi/full/10.1377/forefront.20261029.388798)
- **Paid public data (states):** Rhode Island publishes a price list for APCD extracts — [RI DOH](https://health.ri.gov/sites/g/files/xkgbur1006/files/2025-01/apcd-products-prices.pdf)

### Inferences
- A transparent, published price ladder would itself be a differentiator, because no credible vendor publishes one. A possible ladder: free developer tier, then a monthly self-serve plan, then per-market or per-payer data licenses, then enterprise bulk/share.
- Serif's historical $1,000/month entry point and the $299 per-report figure suggest SMB and startup willingness to pay sits in the hundreds to low thousands of dollars a month. This is an inference from sparse data.

### Gaps
- Typical enterprise annual contract values (ACVs) for Turquoise, Serif, Payerset, Gigasheet or Clarify were not found in public sources. Vendr or G2 pricing data were not retrieved.
- No per-call price for any credible-coverage vendor was found.

---

## 6. Funding, acquisitions and failures (2021-2026)

### Takeaway
Capital is concentrated in Turquoise (about $95-100M, Series C March 2026) and in navigation and benefits companies that use price data. Garner raised $218M in 2026 alone at up to a $2.74B valuation; Sidecar raised $165M in 2024.

Pure-play data vendors raised little: Serif's first institutional round was an undisclosed minority stake (August 2026), and Gigasheet raised about $9M (last round 2022). Payerset's funding was not found.

Consolidation has come through navigation and payments roll-ups:
- Zelis bought Sapphire Digital (2021).
- Vera Whole Health bought Castlight (2022), forming apree health.
- H1 bought Ribbon Health.
- Tendo bought MDsave, now Tendo Care Connect.
- Turquoise bought Bramble Health assets (2024).
- RevSpring agreed to buy Kyruus (2025).

No outright shutdowns of price transparency data startups were confirmed in this research.

### Cited Findings
- **Turquoise:** $40M Series C (March 2026); $30M (January 2024); an earlier $20M round; about $95.3M total; Bramble Health asset acquisition (April 2024) — [Fierce](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments); [Fierce ($20M)](https://www.fiercehealthcare.com/health-tech/price-transparency-startup-turquoise-health-banks-20m-rolls-out-direct-contracting); [Turquoise](https://turquoise.health/resources/blog/turquoise-health-acquires-bramble-health)
- **Serif:** SEVA Growth minority investment (August 2026), its first institutional capital since its 2020 founding; earlier YC seed — [Business Wire](https://www.businesswire.com/news/home/20260819342315/en/Serif-Health-Receives-Significant-Growth-Investment-From-SEVA)
- **Gigasheet:** $7M Series A (June 2022); about $8.8M-$9.0M total — [Latka](https://getlatka.com/companies/gigasheet#competitors)
- **Garner:** $118M Series D at a $1.35B valuation (February 2026); $100M Series E at a $2.74B valuation (May 2026) — [Fierce D](https://www.fiercehealthcare.com/health-tech/care-navigation-startup-garner-health-scores-118m-series-d-135b-valuation); [Fierce E](https://fiercehealthcare.com/finance/care-navigation-startup-garner-health-banks-100m-series-e-274b-valuation)
- **Sidecar:** $125M Series C (unicorn); $165M (June 2024). Totals reported at $328M+ by aggregators (unverified) — [MobiHealthNews](https://mobihealthnews.com/news/self-pay-insurtech-startup-sidecar-health-hits-unicorn-status-125m-series-c); [HIT Consultant](https://hitconsultant.net/2024/06/27/sidecar-health-secures-165m-to-disrupt-employer-sponsored-healthcare)
- **Zelis acquired Sapphire Digital** (completed October 2021) — [Business Wire](https://www.businesswire.com/news/home/20211019005802/en/Zelis-Completes-Acquisition-of-Sapphire-Digital)
- **Vera Whole Health acquired Castlight** at $2.05/share (February 2022), later rebranded apree health. Mergr lists the deal at $370M (third-party) — [Mergr](https://mergr.com/transaction/apree-health-acquires-castlight-health)
- **RevSpring agreed to acquire Kyruus Health** (September 2025, expected to close Q4 2025) — [Fierce](https://www.fiercehealthcare.com/health-tech/revspring-set-buy-kyruus-health-combine-provider-search-scheduling-and-payment)
- **H1 acquired Ribbon Health.** The deal date was not verified this session — [API Evangelist](https://github.com/api-evangelist/h1)
- **MDsave is now Tendo Care Connect** — [CB Insights](https://www.cbinsights.com/compare/mdsave-vs-turquoise-health)
- **Clarify acquired Loyal Health (2026)** per an API Evangelist profile; unverified — [API Evangelist](https://github.com/api-evangelist/clarify-health)
- **IQVIA–Payerset** is a data marketplace partnership, not an acquisition — [IQVIA](https://www.iqvia.com/locations/united-states/library/fact-sheets/payerset-data-solutions-an-iqvia-data-marketplace-partnership)
- **Trilliant retired its Provider Directory API** (July 2025), a product retirement rather than a company failure — [Trilliant](https://www.trillianthealth.com/press/trilliant-health-announces-open-access-to-its-national-provider-directory)
- **Adjacent signal:** Silicon Data raised a $30.5M Series A (August 2026) for AI compute pricing benchmarks. It is not healthcare, but shows investor appetite for "independent benchmark/price index" data businesses — [Business Wire](https://www.businesswire.com/news/home/20260811404419/en/Silicon-Data-Raises-$30.5-Million-Series-A-to-Build-the-Independent-Benchmark-Layer-for-the-AI-Compute-Economy)

### Inferences
- Investors have rewarded *workflow* businesses (navigation, contracting, payments) far more than *data* businesses: compare Garner's valuation with Turquoise's reported $160M valuation (Dealroom, unverified). A new entrant's fundraising story probably needs a path from API data to workflow, or a distribution wedge, rather than "cleaner data" alone.
- The low funding of pure data vendors (Serif, Gigasheet, Payerset) suggests the pure-play market is modest and competitive. It also means incumbents' developer platforms are under-resourced, which is an opening.

### Gaps
- No funding information was found for Payerset, PayerPrice, PayerBenchmark, ClearCost, Medprice AI, MedRates, Loa Care, CostKits or SumHealth.
- No confirmed shutdowns or "failures" of price transparency data startups from 2021-2026 were found. This may reflect search limits rather than absence.
- Not verified: the closing date of the Kyruus deal, the date and price of the H1–Ribbon deal, and the price of the Tendo–MDsave deal.

---

## 7. Gaps and whitespace a new entrant could own

### Takeaway
The most defensible whitespace combines:
1. **Self-serve, transparently priced developer access** to *both* hospital and payer data with credible national coverage. Nobody credible offers instant keys plus published pricing.
2. **Permissive, commercially redistributable licensing**, unlike the Trilliant, Turquoise-research, PRA and RAND terms.
3. **Clean historical time series.** Hospital files are ephemeral, and DoltHub's last snapshot is from 2023.
4. **A provenance-first, LLM-native interface:** an MCP server with row-level citations and explicit "no dollar amount" or "not covered" semantics.
5. **Dual-format support through the 2027 TiC format transition**, plus readiness for the December 2027 prescription drug file.

Consumer-grade price ranges and cash-price focus are already partly occupied by free tools and Sidecar/Epic/Optum. Compliance scoring is partly occupied by PRA, Turquoise, Serif's payer inventory, Payerset's scorecard and open validators.

### Cited Findings
- **Self-serve gap:**
  - Turquoise production credentials require sales — [GitHub](https://github.com/turquoisehealth/turquoise-api-client)
  - H1/Ribbon is request-demo gated with no pricing, sandbox or SDK — [API Evangelist](https://github.com/api-evangelist/h1)
  - Serif and Payerset access clarity scores are 7.9 and 5.3 — [API Evangelist Serif](https://github.com/api-evangelist/serif-health); [API Evangelist Payerset](https://github.com/api-evangelist/payerset)
  - PriceTransparency.io markets explicitly against Turquoise's quote-only contracts — [PriceTransparency.io](https://pricetransparency.io/vs/turquoise-health)
- **Licensing gap:**
  - Trilliant ToS forbid redistributing derived rate data and scripted scraping — [mufflyt docs](https://github.com/mufflyt/hpt_prices_public/blob/main/docs/trilliant_download.md)
  - Turquoise's research dataset is under a non-commercial DUA — [Turquoise](https://turquoise.health/resources/blog/price-transparency-data-for-researchers)
  - Hospital MRFs "carry no reuse licence" — [Pipeworx README](https://github.com/pipeworx-io/mcp-hospital-prices)
  - RateCommons is the open exception (CC BY 4.0), payer-only, with partial UHC — [RateCommons](https://github.com/Harshu-Pande/ratecommons)
- **Historical data gap:** hospital files are "ephemeral... there's no official archive" — [nathansutton/hospital-price-transparency](https://github.com/nathansutton/hospital-price-transparency). DoltHub snapshots stop at Q3 2023 — [DoltHub](https://dolthub.com/blog/2025-01-28-state-of-hospital-price-transparency-data). Payerset added "rates over time" only in December 2024, inside its paid platform — [Payerset](https://github.com/payerset/docs/blob/main/using-the-payerset-platform/release-notes.md)
- **Data usability gap:**
  - Only 18% of compliant hospitals post dollar prices for at least half of items — [Healthcare Dive](https://www.healthcaredive.com/news/hospital-compliance-price-transparency-regulations-pra-report/830087/)
  - TiC data contain incomplete or implausible rates — [Health Affairs](https://www.healthaffairs.org/doi/full/10.1377/forefront.20261029.388798)
  - 7.27% claims-to-TiC match in Georgia — [Georgia APCD](https://apcd.georgia.gov/node/966)
  - Market demand for rate validation shows in Turquoise's Clear Rates ("one clear, auditable rate") — [Fierce](https://www.fiercehealthcare.com/health-tech/turquoise-health-raises-40m-power-healthcare-contracts-payments)
- **Coverage gaps in public data:**
  - TiC lacks Medicare Advantage and Medicaid managed care rates — [Georgetown CHIR](https://chir.georgetown.edu/?p=8347)
  - APCDs exclude self-funded ERISA plans — [Health Affairs](https://www.healthaffairs.org/do/10.1377/forefront.20260105.797041/full/)
  - The prescription drug MRF only starts in December 2027 — [AJMC](https://www.ajmc.com/view/cms-moves-tic-reporting-to-quarterly-sets-drug-file-timeline)
- **AI/LLM interface:**
  - Many MCP servers exist, but they are licensed-only (Payerset, Turquoise prod) or narrow (Pipeworx keeps only 70 shoppable services and DRGs; clear-pricer covers three hospitals). Others are unverified (MedRates, Medprice AI) — sources in Section 1.
  - Agent-readiness scores are low for most vendors (Gigasheet 3.0 "human-only") — [API Evangelist](https://github.com/api-evangelist/gigasheet)
- **Regulatory tailwind:** the October 2026 TiC rule makes files network-level, quarterly and discoverable via a root text file. This simplifies crawling — [CMS fact sheet](https://www.cms.gov/newsroom/fact-sheets/transparency-coverage-final-rules-cms-9882-f). CMS "does not have an available list of vendors" for estimator tools, so there is no government-anointed vendor — [CMS FAQ](https://www.cms.gov/files/document/hospital-price-transparency-frequently-asked-questions.pdf)
- **Compliance scoring is crowded:** PRA reports, Turquoise payer and hospital scores, Serif's payer inventory scores and Payerset's Payer Transparency Scorecard — [Payerset docs](https://github.com/payerset/docs). Trilliant's CMS 3.0 conformance stats — [Business Wire](https://www.businesswire.com/news/home/20260714227982/en/Trilliant-Health-Finds-90.3-of-Hospital-Price-Transparency-Files-Meet-the-CMS-3.0-Standard). Open-source validators: Rust ports of the CMS validator, mrf-honest — [GitHub topic](https://github.com/topics/price-transparency)

### Inferences
Candidate whitespace, ranked by the evidence above:
1. **The "Stripe for price transparency" developer tier.** Instant keys, published usage pricing, a generous free tier, OpenAPI plus SDKs, a sandbox with real data, documented rate limits and status page, and webhooks on file and rate changes. Target startups, digital health, benefits tech, insurtech, journalists and researchers that today are priced out by quote-only enterprise contracts or stuck with unverified micro-vendors.
2. **Unified hospital and payer index with crosswalks.** One query model across hospital MRFs and TiC files. It needs CCN↔NPI↔TIN↔EIN crosswalks, normalized payer, plan and network names, and a "rate basis" taxonomy (dollar vs. percent-of-charges vs. algorithm vs. per diem). Most low-cost players do only one side: Trilliant, PRA, Medprice and Pipeworx are hospital-only; RateCommons and PayerBenchmark are payer-only.
3. **A point-in-time historical archive as a product.** Versioned snapshots with valid_from/valid_to, diffs and "what changed this quarter" feeds. Useful for contract negotiation, research and journalism, and hard for late entrants to back-fill.
4. **Trust layer.** Row-level provenance (source file URL, hash, effective date, MRF version), outlier flags anchored to Medicare multiples, and a confidence or completeness score per payer-provider-code. This answers the Health Affairs and Georgia APCD critiques. Open projects (clear-pricer, Pipeworx, RateCommons) show the pattern but lack scale.
5. **A permissive or clear commercial license.** For example: redistribution allowed with attribution, or derived-works-friendly terms. This contrasts with Trilliant and Turquoise research terms, and the entrant could compete with or partner with RateCommons. Beware the AMA CPT descriptor license.
6. **An LLM-native interface with honest semantics.** A free hosted MCP with broad coverage that returns citations and explicit "no published dollar rate / not in network / file not found" reasons. Distribute through the Claude, ChatGPT and Gemini connector directories and the MCP Registry.
7. **Format-transition and drug-file readiness.** Ingest both legacy plan-level and new network-level TiC files through 2027, and be first with normalized December 2027 prescription drug MRFs. Epic and Optum are already moving on drug price display.
8. **Lower-priority or crowded areas.** Compliance scoring (crowded but cheap to add as a feature), consumer cash-price ranges (free tools abound; low willingness to pay), and personalized out-of-pocket estimates (needs eligibility, accumulators and BAAs; Turquoise is already there).

### Gaps
- No direct customer-demand data was found: no survey of developers or startups on willingness to pay for price transparency APIs, and no count of companies building on these APIs.
- No public benchmark of normalization accuracy across vendors exists. An entrant would need to create its own evaluation, perhaps using APCD or claims samples.
- How Turquoise's free demo tier, Trilliant's free download and RateCommons will evolve in 2027 is unknown and could compress the free/self-serve whitespace.
