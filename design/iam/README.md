# IAM and account policy templates

Templates for the AWS account structure in [`docs/architecture/02-data-sovereignty-and-accounts.md`](../../docs/architecture/02-data-sovereignty-and-accounts.md) and the access model in [`docs/architecture/08-access-control.md`](../../docs/architecture/08-access-control.md).

Replace the placeholders before use: `<ORG_ID>`, `<GLOBAL_DATA_ACCOUNT_ID>`, `<COUNTRY_ACCOUNT_ID>`, `<KR_PROD_ACCOUNT_ID>`, `<COUNTRY>` (lower-case bucket code, e.g. `kr`), `<COUNTRY_CODE>` (ISO alpha-3, e.g. `KOR`), `<COUNTRY_REGION>` (e.g. `ap-northeast-2`), `<API_ID>`, `<COUNTRY_CORE_KEY_ID>`, `<GLOBAL_LAKE_KEY_ID>`.

| Folder | File | Attach to | Purpose |
|---|---|---|---|
| `scp/` | `01-baseline-guardrails.json` | Root of the organization | No account can leave the organization, switch off CloudTrail, Config, GuardDuty or Security Hub, or act as root |
| `scp/` | `02-region-lock-korea.json` | Countries OU / Korea OU | Korean workloads run only in Seoul (`ap-northeast-2`). Copy and change the region for each new country |
| `scp/` | `03-protect-global-data-access.json` | Countries OU | Country administrators cannot delete or edit the holding company's roles, lock it out of KMS keys, rewrite core bucket policies, or copy data outside the organization |
| `roles/` | `global-data-reader.trust.json` + `.permissions.json` | `SaessakGlobalDataReader` in each country account | The holding company (UK) reads every table and file of the country |
| `roles/` | `global-export.permissions.json` | `SaessakGlobalExport` in each country account | Daily replication of curated country data into the global lake, into that country's own landing prefix only |
| `roles/` | `ai-pipeline.permissions.json` | `SaessakAiPipeline` in each country account | Training and batch scoring jobs: read curated data, write models and predictions, publish decisions for approval |
| `roles/` | `edge-hub-iot-policy.json` | AWS IoT Core policy on the certificate of each site store | A site store can publish and subscribe only under its own hub's MQTT topics |
| `roles/` | `edge-hub-ingest.permissions.json` | IoT credentials-provider role alias | Site store uploads of large batches go only to its own prefix |
| `permission-sets/` | `holdings-board.json` | IAM Identity Center permission set, global data account | UK board and global data team: query the global lake, assume the reader role in any country, publish standards |
| `permission-sets/` | `country-executive.json` | Permission set, country account | Country CEO and finance: all country dashboards, queries and costs |
| `permission-sets/` | `hub-manager.json` | Permission set, country account | Hub manager: dashboards and files of their own hub only (attribute-based on the `hub_id` tag) |
| `resource-policies/` | `country-core-kms-key-policy.json` | Customer managed key tagged `saessak:data-tier = country-core` | The holding company can always decrypt country data |
| `resource-policies/` | `global-lake-bucket-policy.json` | Global lake bucket (UK) | Each country writes only into its own landing prefix and cannot read the global lake |
| `cloudformation/` | `holdings-access-stackset.yaml` | Service-managed StackSet from the management account to the Countries OU | Creates `SaessakGlobalDataReader` and `SaessakGlobalExport` automatically in every new country account |

Database-level roles and row-level security for the same people are in [`design/sql/050_roles_and_rls.sql`](../sql/050_roles_and_rls.sql).

Proposed platform access design ([document 20](../../docs/architecture/20-identity-and-access.md)): `policy/iam_policy.json` is the one source of roles, servers and rights, `policy/build_policy.py` makes the SQL and the document tables from it, and `tests/` checks the rules in PostgreSQL 16 (`python -m pytest design/iam/tests -q`).
