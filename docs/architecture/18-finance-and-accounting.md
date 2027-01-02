# 18. Finance and accounting

**Status:** proposal for review, version 0.2, 2027-01-02. No hub is in operation yet. Access rules, labour cost groups and accounts are proposals. Funding amounts, budgets, pay and contracts are not in this public repository; only the structure is.

The platform keeps its own management accounts: unit cost, profit by entity and hub, use of funds, and budget against actual are closed every month without a separate accounting program. The same records supply the figures for tax filings, payroll filings, statutory closing and audit. A licensed tax accountant files and signs them.

## Two companies, two sets of books

Work in Korea is split between two companies (founder's structure, 2027-01-02). The legal structure stays simple and the platform joins the process across both.

| Entity | Does | Books | Divisions (`business_division`) |
|---|---|---|---|
| Agricultural Production Corporation (the production company, or farming corporation) | Grows crops, keeps poultry, recycles by-products, makes and sells fertilizer, produces farm-linked energy | Its own set | `CROPS`, `LIVESTOCK`, `FERTILIZER`, `SHARED` |
| Saessak Holdings Korea | Distribution and logistics, sales and stores, food processing and restaurants; holds the shares of the production company | One set, results by division | `DISTRIBUTION`, `STORES`, `FOOD_PROCESSING`, `SHARED` |
| Saessak Holdings Ltd | Global holding company | Its own set | None |

* **Divisions are not companies.** Nothing is invoiced between two divisions of Saessak Holdings Korea. FACT-047 shows each account by division, and the divisions add up to the entity. Goods that move between divisions change stock, not sales.
* **`SHARED`** holds cost that serves the whole entity: the sales head office, the production department heads and the holding work of Saessak Holdings Korea; for the production company, cost that cannot be assigned to one division. It is shown on its own line and not spread silently.
* **Farming divisions are kept apart** because tax relief for an agricultural company depends on the kind of income. The tax accountant confirms the classes.
* **Value added tax:** Saessak Holdings Korea is expected to sell both exempt goods (unprocessed produce) and taxable goods (processed food, meals). Input tax shared by both has to be apportioned, so shared purchases keep their own lines.
* **By-products stay in one company.** Spent substrate and manure arise in the production company and are used by its own fertilizer plant (FACT-037, FACT-038), so they need no intercompany invoice. Eggs, fresh produce and anything else that crosses to Saessak Holdings Korea does (FACT-020). Leftovers coming back from stores also cross between the companies.
* **Energy is for the farm's own use** in this model. It lowers the energy cost of the production company and creates no sale. Selling electricity, also to Saessak Holdings Korea, is not modelled: it is not in the list of permitted businesses of an agricultural company in the [enforcement decree in force since 2027-01-01](https://lawplayer.com/kr/act/011084). No energy plant is modelled yet.

| Source | Division |
|---|---|
| FACT-043 and labour in FACT-015 | `business_division` of the labour cost group (DIM-308) |
| Other cost in FACT-015 | Production company: the crop, egg or fertilizer work that used it; otherwise `SHARED` |
| FACT-014 sales | Direct supply: `DISTRIBUTION`; fertilizer: `FERTILIZER` |
| FACT-033 store sales | `STORES` |
| FACT-029 purchases | Kitchen and bakery ingredients: `FOOD_PROCESSING`; poultry feed: `LIVESTOCK`; goods bought for resale: `DISTRIBUTION` |
| FACT-020 | Seller side: `CROPS` or `LIVESTOCK`. Buyer side: `DISTRIBUTION`, which supplies kitchen and stores; feed-use sale: `LIVESTOCK` |

## What is done where

| Work | Where it is done | Source |
|---|---|---|
| Unit cost, profit by entity and hub, budget against actual | OLAP warehouse, monthly close | FACT-014, 015, 020, 029, 033, 043, 046 into FACT-047 |
| Funds received and used, by funding stage | OLAP warehouse | FACT-044, FACT-045 |
| Assets, depreciation, book value | OLAP warehouse | DIM-612, FACT-046 |
| Names, resident registration numbers, pay of each person, business registration numbers, bank accounts, invoices and contracts | Finance server only ([11](11-operational-systems.md)) | Never loaded into OLAP |
| Tax invoices, tax returns, payroll filings, statutory accounts | Tax accountant, with files made by the platform | Filing pack, see below |
| Outside ledger | Not needed to run the business. Can be connected later through `external_account_code` in DIM-613 | FACT-047 keeps the outside amount and the difference |

```mermaid
flowchart LR
  OPS["Operating facts<br/>harvest, sales, purchases,<br/>intercompany, stock"] --> CLOSE
  FIN[("Finance server<br/>people, pay, invoices,<br/>bank, contracts")] -- "totals only" --> FACTS["Labour cost, funding,<br/>fund use, assets<br/>FACT-043 to FACT-046"]
  FACTS --> CLOSE["Monthly close<br/>FACT-047"]
  CLOSE --> REP["Cost, profit,<br/>use of funds,<br/>budget against actual"]
  CLOSE --> PACK["Filing pack<br/>totals checked against details"]
  FIN -- "details" --> PACK
  PACK --> TAX["Tax accountant<br/>files and signs"]
  TAX -- "statutory amounts" --> CLOSE
```

## Labour cost: from the hub crew to the sales company

Labour is not one number per crate. Each labour cost group (DIM-308) belongs to one layer, one employer and one thing it is charged to.

| Layer | Groups | Employer | Level | Charged to | Split by |
|---|---|---|---|---|---|
| 1 Hub crew | Microgreens crews, leafy-green crew | Production company | Hub | The crop they grow | Direct |
| 2 Hub shared | Quality team, facility team | Production company | Hub | All crops of the hub | Crates harvested |
| 3 Production management | Hub office; production CEO and section managers; department heads | Production company; department heads Saessak Holdings Korea | Hub, several hubs, country | All crops | Crates harvested; hubs managed |
| 4 Sales and delivery | Sales head office, logistics center and delivery | Saessak Holdings Korea | Country, hub | Sales | Kilograms sold |
| 5 Kitchen and stores | Central kitchen, bakery, store supervisors, store staff | Saessak Holdings Korea | Hub, store | Store sales | Direct; kitchen batches; store sales |
| 6 Farm and by-products | Poultry farm, fertilizer plant | Production company | Hub | Eggs, fertilizer | Direct |
| 7 Holding | Staff and directors of Saessak Holdings Ltd | Holding company | Group | Group | Not charged on |

Read together, the layers answer three different questions:

| Question | Layers |
|---|---|
| What does a kilogram cost to grow at this hub? | 1, 2, 3 |
| What does it cost to sell and deliver it? | 4, 5 |
| What does the whole group spend on people? | 1 to 7, each group counted once |

Produce passes from the production company to Saessak Holdings Korea at a transfer price (FACT-020). That price already covers production labour, so the production labour is never added again to the cost of the sales company. Sales between group entities are removed in the consolidated report (`eliminated_in_group` in DIM-613).

**Not decided:** headcount of the department heads, the bakery and the holding company. These groups exist in DIM-308 and are not generated. In the simulation, head offices scale with the number of SS module sets, so larger hubs are charged several hub offices; the staffing plan for larger hubs will replace this.

## Funding and assets

* **Funding stages** (DIM-611): pre-seed, seed, series A, series B. The public files hold the names only.
* **Funding** (FACT-044): planned, committed and received amounts; equity, group equity, group loans, bank loans and repayments, with the receiving and the paying entity.
* **Fund use** (FACT-045): budget, signed contract and payment are three entry types on the same line, by stage, hub, asset and account. Budget versions are kept. Funds left = received minus paid; still free = received minus paid minus contracts not yet paid.
* **Assets** (DIM-612, FACT-046): land, building and equipment of each hub. Straight-line depreciation: buildings 40 years (founder decision, 2026-12-29), equipment 20 years (PLACEHOLDER), land none. Tax rules can use other useful lives; the difference is recorded as an explained difference in FACT-047.

## Monthly close

| Step | What happens | Who |
|---|---|---|
| 1 | Operating facts of the month are loaded and pass the data checks | Platform |
| 2 | Finance sends labour totals per group, funding, payments and asset additions | Finance team |
| 3 | The platform adds up each account (DIM-613) per entity, division and hub | Platform |
| 4 | Checks: labour in FACT-015 equals FACT-043; seller and buyer amounts in FACT-020 agree; assets roll forward from last month; cash agrees with the bank statement on the finance server | Platform, finance team |
| 5 | The close is approved; its status becomes CLOSED | Executive |
| 6 | A later correction is a new version. Closed rows are never changed | Finance team, approved by an executive |

Cash, receivables and payables come from the finance server. They are entered as totals, because the OLAP model holds no bank or invoice records.

## Filing packs

A filing pack is one export with two parts: totals from OLAP, and the details behind them from the finance server. Both are made for the same entity and period and compared line by line before the pack is released. The list below says what the platform can supply. The tax accountant confirms which forms, rates and dates apply, and whether each product is taxable or exempt.

| Filing | From OLAP | Only on the finance server | Files |
|---|---|---|---|
| Tax invoices | Date, product, quantity, supply amount, value added tax treatment and amount (FACT-014, FACT-020) | Buyer's name and business registration number, invoice approval number | Finance team through an invoice issuing service |
| Value added tax | Sales and purchases by treatment: FACT-014, 015, 020, 029, 033, 045 | Each invoice and card slip | Tax accountant |
| Corporate tax | Profit by entity (FACT-047), depreciation (FACT-046), stock (FACT-011, 025, 030), sales between related entities (FACT-020) | Tax adjustments, contracts, evidence | Tax accountant |
| Payroll withholding tax | Number of people and total pay by entity, used as a check (FACT-043) | Each person's pay, tax and resident registration number | Tax accountant or payroll service |
| Four social insurances | Employer share in total by entity, used as a check (FACT-043) | Each person's enrolment and contribution | Tax accountant or payroll service |
| Statutory closing | Account balances and movements (FACT-047), assets, stock, funding | Bank confirmations, contracts, the statutory ledger | Tax accountant |
| Audit | Any total traced back to its fact rows, close versions, `meta.audit_log` | Original documents | Auditor, read only |

`vat_treatment` stays empty until the tax accountant has classified the line. An empty value blocks the pack; the platform does not guess.

**Management accounts are not statutory accounts.** The two can differ, for example in depreciation. FACT-047 keeps the statutory amount next to the platform amount, with the reason for each difference.

## Who can see what (proposal)

The finance team, auditors and executives have access. Roles are defined in [08](08-access-control.md) and enforced in [`050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql).

| Data | Finance team | Auditor | Executive | Everyone else |
|---|---|---|---|---|
| Labour cost by group, funding, fund use, assets | Read, enter, correct | Read | Read | No access |
| Monthly close | Read, add a new version | Read | Read, approve | No access |
| Filing packs | Make, download | Read | Read, approve | No access |
| Pay and resident registration number of one person | Payroll staff only | Hidden; opened for a stated reason | Hidden; opened for a stated reason | No access |
| Audit log | No access | Read | Read | No access |

* **Each opening of one person's pay** is logged with who, when and why. Viewing totals is logged by the API as well.
* **Small groups:** a labour cost group with fewer than 5 people (PLACEHOLDER) carries `is_small_group`. Reports and exports show it only merged with another group, so that nobody's pay can be worked out.
* **Saessak Holdings Ltd** reads every country's finance facts, as it reads all other data ([02](02-data-sovereignty-and-accounts.md)). Details of single persons stay on the country's finance server.
* **The AI service** reads costs for its proposals. It does not read funding, fund use or the monthly close.
* **Public files:** the dictionary, this page and synthetic data. Real finance data is never published.

## What the simulation fills

| Table | Simulated | Basis |
|---|---|---|
| FACT-015 Cost | Yes | Yearly plan lines by day, seed per kilogram, medium per crate, cartons and freight per box |
| FACT-043 Labour cost | Yes | Plan headcount by group x average cost per head of the team. Not a salary |
| FACT-046 Asset balance | Yes | Estimated building and equipment cost of the results page; no land |
| FACT-044 Funding, FACT-045 Fund use | No, empty | Amounts are not public |
| FACT-047 Management account | No, empty | Starts with the first real monthly close |

The view `v_labor_cost_by_layer` shows people and labour cost by month, hub, entity and layer. Validation check V-13 proves that labour in FACT-015 and FACT-043 is the same amount.

## Open points

| Point | Who decides |
|---|---|
| Value added tax treatment of each product and menu item; key for shared input tax | Tax accountant |
| Income classes of the production company for tax relief | Tax accountant |
| Whether Saessak Holdings Korea buys the produce or sells it on commission. The model assumes it buys | Founder |
| Fields that depend on that choice: contract, price basis, accepted quantity, invoice approval, returns, payment and offset between the two companies | After the choice |
| Accounts and account numbers for statutory books | Tax accountant |
| Useful life of equipment for management accounts | After maintenance quotes |
| Headcount of department heads, bakery and holding company | Founder |
| Limit for small groups; reasons that allow opening one person's pay | Founder and auditor |
| Invoice issuing service and payroll service | Finance team, when hired |
