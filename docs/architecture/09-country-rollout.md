# 09. Rolling the platform out to another country

**Status:** design for review, version 0.2, last updated 2026-12-30 (first version 2026-12-20). No hub is in operation yet.

Korea is the first country. Every other country gets the same platform from the same templates; only names, region, currency and the local hub network change. The holding company's control is built in from the first hour, because it comes from the organization, not from the country.

## What is the same and what changes

| Same in every country | Changes per country |
|---|---|
| Field dictionary, star schema, API contracts | Country code (`KOR`, `JPN`, ...), AWS region, local currency |
| Site store image, VLAN and firewall template | Hub codes, axes, service areas, delivery lines, hub grades |
| Roles, scopes, database groups, row-level security | People in each group |
| SCP guardrails and holdings access roles | Region in the region-lock SCP |
| AI models and pipelines (retrained on local data) | Local varieties mapped to the global catalogue, local price guidelines |
| Daily replication to the global lake | Landing prefix `country=XXX` |

## Steps

```mermaid
flowchart TB
  A["1. Sign the intercompany data licence<br/>record in data_licence_register"] --> B["2. Create Country OU and accounts<br/>xx-prod, xx-staging, xx-dev, network-xx<br/>(Control Tower Account Factory)"]
  B --> C["3. Attach SCPs<br/>baseline, region lock (local region), protect holdings access"]
  C --> D["4. StackSet deploys holdings roles automatically<br/>SaessakGlobalDataReader, SaessakGlobalExport"]
  D --> E["5. Deploy the platform stack<br/>VPC, API, Cognito, IoT Core, Aurora, S3 zones, KMS keys tagged country-core"]
  E --> F["6. Create the schema from design/sql<br/>000 to 050"]
  F --> G["7. Load country master data<br/>legal entities, hubs, service areas, varieties mapped to global codes"]
  G --> H["8. Turn on replication to the global lake<br/>add country to dim_country and the bucket policy"]
  H --> I["9. Connect the first hub<br/>certificate, VPN, site store image"]
  I --> J["10. Run on synthetic data, then pilot data<br/>simulator with the local hub network"]
```

| Step | Owner | Time |
|---|---|---|
| 1 Licence | Holdings, country company, counsel | Before anything else |
| 2 to 4 Accounts, guardrails, holdings roles | Holdings platform team | 1 day |
| 5 to 6 Platform stack and schema | Holdings platform team (infrastructure as code) | 1 to 2 weeks |
| 7 Master data | Country company with holdings | 1 to 2 weeks |
| 8 Replication | Holdings | 1 day |
| 9 First hub | Country company, site installer | 1 week per hub after the building is ready |
| 10 Synthetic then real data | Country company, holdings data team | Ongoing |

## Global identifiers

Inside a country, hub and module IDs stay as they are (`GJ-01`, `GJ-01-F01-SS-08-01`). In the global lake every row also carries `country_code`, so the global key of a hub is (`KOR`, `GJ-01`). Two countries may therefore use the same hub code without conflict, and no country's IDs need to change when a new one joins.

Varieties are the exception: each local variety ID is mapped to a group code in `dim_global_variety` (for example `GV-MG-RAD-001`), so prices, yields and quality can be compared across countries for the same variety.

## Local law

Each country's operating data is hosted in that country's region (region-lock SCP). The holding company's access is read access within the same AWS organization plus the replica in London. Before go-live in a new country, check that country's rules on transferring business data abroad and on employee data, and record the outcome with the licence. Korea has no customer personal data on the platform (see [02](02-data-sovereignty-and-accounts.md)).
