# 02. Data sovereignty and AWS account structure

**Status:** design for review, version 0.3, last updated 2027-01-02 (first version 2026-12-20). No hub is in operation yet.

Saessak Holdings Ltd (UK) must be able to see every region's varieties, supply prices and full operating records, and make group decisions from them. That control is built in two ways that back each other up:

* **Technical:** the UK company owns the AWS organization. Every country runs inside an account the UK company created, under guardrails country administrators cannot remove, and the UK company has a read role in every country account that the country cannot delete.
* **Contractual:** an intercompany data licence says the operating data belongs to the holding company and the country company has a right to use it.

Either one alone is weak. Owning the servers without the contract leaves ownership of the data open to argument; a contract without the technical control can be ignored in practice.

## AWS organization

```mermaid
flowchart TB
  MGMT["Management account<br/>owned by Saessak Holdings Ltd (UK)<br/>billing, Organizations, IAM Identity Center, StackSets"]
  MGMT --> SEC["Security OU"]
  MGMT --> INF["Infrastructure OU"]
  MGMT --> GLO["Global OU"]
  MGMT --> CTY["Countries OU"]
  MGMT --> SBX["Sandbox OU"]
  SEC --> LOG["log-archive<br/>CloudTrail and Config of every account,<br/>object lock"]
  SEC --> AUD["security-audit<br/>GuardDuty, Security Hub administrator"]
  INF --> NET["network-kr<br/>Transit Gateway, VPN to hubs"]
  GLO --> GDA["global-data (London)<br/>global lake, standards, board dashboards"]
  CTY --> KR["Korea OU"]
  CTY --> NX["Next country OU<br/>(same template)"]
  KR --> KRP["kr-prod (Seoul)<br/>Saessak Holdings Korea platform"]
  KR --> KRS["kr-staging (Seoul)"]
  KR --> KRD["kr-dev (Seoul)<br/>simulator runs, synthetic data"]
  SBX --> SB["sandbox accounts"]
```

| Account | Region | Owner of the work in it | Contents |
|---|---|---|---|
| Management | London (`eu-west-2`) | Saessak Holdings Ltd | Organizations, consolidated billing, IAM Identity Center (single sign-on for everyone), StackSets. No workloads |
| log-archive | London | Holdings | Organization CloudTrail and AWS Config history of every account, write-once (S3 Object Lock) |
| security-audit | London | Holdings | GuardDuty and Security Hub administrator for all accounts |
| network-kr | Seoul (`ap-northeast-2`) | Holdings, operated for Korea | Transit Gateway, Site-to-Site VPN to every hub, shared with kr-prod and kr-staging |
| global-data | London | Holdings | Global lake (S3 + Iceberg), Athena, QuickSight board dashboards, Global Platform API |
| kr-prod | Seoul | Saessak Holdings Korea | National Platform API, national warehouse, country lake, AI pipeline, IoT Core for the site stores of the hubs |
| kr-staging, kr-dev | Seoul | Saessak Holdings Korea | Same stack for testing; kr-dev also runs the simulator to produce synthetic data |

## Guardrails country administrators cannot remove

Service control policies (SCPs) are set on the organization by the management account and apply to everyone in a country account, including its administrators. Templates are in [`design/iam/scp/`](../../design/iam/scp/).

| SCP | Effect |
|---|---|
| [`01-baseline-guardrails`](../../design/iam/scp/01-baseline-guardrails.json) | No account can leave the organization, switch off CloudTrail, Config, GuardDuty or Security Hub, or use its root user |
| [`02-region-lock-korea`](../../design/iam/scp/02-region-lock-korea.json) | Korean workloads run only in Seoul, so Korean operating data stays in Korea at the source |
| [`03-protect-global-data-access`](../../design/iam/scp/03-protect-global-data-access.json) | Country administrators cannot delete or change the holding company's roles, cannot lock it out of the encryption keys, cannot change core bucket policies, and cannot copy data to any account outside the organization |

## How the holding company sees everything

Two paths, so the UK company never depends on the country company's cooperation:

1. **Pull (read in place).** A role `SaessakGlobalDataReader` exists in every country account. It is created by a StackSet from the management account ([`holdings-access-stackset.yaml`](../../design/iam/cloudformation/holdings-access-stackset.yaml)) the moment a country account joins the Countries OU. Only people signed in to the global-data account as board or global data team can assume it. It reads every S3 object and every warehouse table of the country (database login `uk_global_reader`, member of `grp_global_reader`, which row-level security never filters). The country's encryption keys always allow it to decrypt ([key policy](../../design/iam/resource-policies/country-core-kms-key-policy.json)).
2. **Push (daily replica).** Each country's curated data is replicated every day into the global lake in London under its own prefix (`landing/country=KOR/`), using `SaessakGlobalExport`. The global lake keeps the full detail, not just totals: every fact and dimension table, with `country_code` added ([`design/sql/global/010_global_lake_tables.sql`](../../design/sql/global/010_global_lake_tables.sql)). A country can write only into its own prefix and cannot read the global lake ([bucket policy](../../design/iam/resource-policies/global-lake-bucket-policy.json)).

Every assumption of the reader role is logged in the organization trail in log-archive, so access by the holding company is itself on record.

## What the holding company decides with it

| Data the UK sees | Decision it supports | Sent back down as |
|---|---|---|
| Varieties grown, yield and quality by hub and recipe, in every country | Which varieties the group approves, withdraws or trials | Global variety catalogue (`dim_global_variety`) |
| Recipe comparison results (real trials and simulation) | Which recipe version becomes standard | Recipe release (becomes a DIM-102 version in each country) |
| Supply prices by variety, channel and month in USD | Floor, target and transfer prices | Price guideline per country |
| Output, capacity use, shortages, inter-hub transfers | Where to add a module set or a new hub | Group decision register |
| Cost and margin by legal entity | Intercompany pricing, investment | Group decision register |

Standards are published through the [Global Platform API](../../design/api/global-platform-api.yaml) and pulled by each country platform.

## Intercompany data licence

A short licence between Saessak Holdings Ltd (licensor) and each country operating company (licensee). Main terms to put in it:

| Clause | Content |
|---|---|
| Ownership | All operating data generated by the platform (production, environment, quality, resource, logistics, sales, cost, AI outputs) and all derived data, models and recipes belong to Saessak Holdings Ltd |
| Licence | The country company has a non-exclusive, non-transferable right to use the data to run its business in its territory, for the term of the licence |
| Access | The licensor has continuous, unrestricted read access to all data, through the technical means described in this document; the licensee may not restrict or degrade it |
| Hosting | Data is hosted in AWS accounts owned by the licensor's organization; the licensee may not move it outside |
| Standards | The licensee applies the varieties, recipes and price guidelines the licensor publishes |
| Third parties | No disclosure to third parties without the licensor's written consent |
| End of licence | Data stays with the licensor; the licensee keeps a copy only where local law requires it |
| Records the licensee must keep locally | Statutory accounting, tax and employment records stay with the licensee as local law requires; copies are part of the licensed data |

Each signed licence is recorded in `saessak_global.data_licence_register`. Have counsel in the UK and in each country finalise the wording.

## Personal data

The data platform holds no customer identity: store sales are card payments without a name, and buyer names, addresses and phone numbers of homepage orders stay on the order server under the rules in [11](11-operational-systems.md#keeping-and-deleting-buyer-data). Pay per person and ID numbers stay on the finance server. CCTV stays on the hub's local network and is never uploaded. Employee data is limited to what operations need (employee ID, role, hub, certifications) and is covered by consent given at hiring.
