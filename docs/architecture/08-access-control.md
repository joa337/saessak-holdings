# 08. Access roles and permissions

**Status:** design for review, version 0.7, last updated 2027-01-01 (first version 2026-12-20). No hub is in operation yet.

## Principles

* **One sign-in for people.** Everyone signs in through AWS IAM Identity Center (single sign-on, multi-factor authentication required). Access is given by group, never to individuals one by one.
* **Same role, three enforcement points.** A role is defined once and enforced in the AWS account (IAM permission set), in the API (OAuth scopes) and in the database (group role and row-level security).
* **Hub scope by attribute.** A hub manager's `hub_id` attribute in the directory limits what they see in dashboards, files and the warehouse. Moving a manager to another hub is one attribute change.
* **The holding company always reads.** The UK roles are outside the country's control ([02](02-data-sovereignty-and-accounts.md)).
* **Reading, proposing, approving and executing are four separate rights.** No person's or system's role joins proposing with approving, and only the site store's own controllers execute ([15](15-mcp-and-control-boundary.md)).
* **Least privilege for machines.** Each system has its own client and role with only the scopes it needs.

## Roles

| Role | Who | Sees | Can change | Approves |
|---|---|---|---|---|
| Holdings board | Saessak Holdings Ltd directors | Every country, every table, global lake | Group standards: variety catalogue, recipe releases, price guidelines, group decisions | Group decisions |
| Global data team | Holdings analysts and platform engineers | Every country, every table | Global lake reference data, replication | |
| Country executive | Country CEO and other executives | Everything in the country, including cost, intercompany margin, funding and the monthly close; pay of one person is hidden | Country master data (audited) | Price changes beyond a manager's limit; the monthly close |
| Finance team | Finance staff ([18](18-finance-and-accounting.md), proposal) | Everything in the country; pay of one person for payroll staff only | Labour cost totals, funding, fund use, assets, new versions of the monthly close | |
| Production director | Director responsible for production | All production-side data in the country, all hubs | Production plans, recipes in use, setpoints, production fact corrections (audited) | Production allocation, inter-hub transfers, environment adjustments |
| Quality director | Director responsible for quality | All production and quality data in the country | Quality standards, quality fact corrections (audited) | Recipe adoption, quality holds |
| Hub manager | Manager of one or more hubs | Production, environment, quality, harvest, capacity of their own hubs only; transfers touching their hubs | Operator decisions at the hub | Environment adjustments for their hub |
| Hub operator | Staff at a hub | The control panel screen at the hub and the hub screens of the staff portal | Accept or reject inbox messages, record work | |
| Sales manager | Sales business management | Orders, sales, stock, logistics, demand, prices; no environment, cost or intercompany data | Orders, customer master, store master | Price changes within the holdings guideline |
| Team lead (system operator) | Lead of a team that runs an internal server ([11](11-operational-systems.md), proposal) | Their own server and their team's records in the warehouse | Team members and roles, the team's working settings, corrections to the team's own records (audited) | AI decisions for the team's area within limits |
| Store staff | Store employees | POS only | Sales at the till | |
| Auditor | Internal or external auditor | Everything, read only, plus the audit log; pay of one person is hidden and opened only for a stated reason | Nothing | |
| Platform administrator | Country platform engineers | Infrastructure, not business data by default | Infrastructure within the SCP guardrails | |

## Machine identities

| System | Credential | API scopes | Database group |
|---|---|---|---|
| Site store of a hub `edge-XX-nn` | X.509 certificate (IoT Core) + OAuth client | `hub.ingest`, `hub.inbox`, `master.read` for its own hub | none (through the API only) |
| Store POS server, order server | OAuth client per server | `sales.write`, `sales.read` | none |
| Ingest loader | IAM role | | `grp_ingest_service` (insert only) |
| AI pipeline | IAM role `SaessakAiPipeline` + OAuth client | `ai.train`, `ai.run`, `analytics.read` | `grp_ai_service` (read all, add predictions and proposals; cannot approve) |
| Approval step | Service role, acts only on a signed-in person's answer or a released rule of DIM-504 | `decision.approve`, from the person's sign-in | `grp_approval_service` (sets approval status, approver and plan reference only) |
| Public MCP server, outside AI | None: it reads published files | none | none ([15](15-mcp-and-control-boundary.md)) |
| Global export | IAM role `SaessakGlobalExport` | | |
| Holdings reader | IAM role `SaessakGlobalDataReader` + OAuth client | `global.read` | `grp_global_reader` |

## Permission matrix (warehouse)

`R` read, `W` write, `R*` read filtered to own hubs, `-` none. Implemented in [`design/sql/050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql).

| Data | Holdings | Country exec | Finance team | Production / quality director | Hub manager | Sales manager | AI service | Ingest | Auditor |
|---|---|---|---|---|---|---|---|---|---|
| Dimensions (master data) | R | R | R | R, W for recipes, setpoints, quality standards | R | R | R, W for AI model and run | W | R |
| Production plan, events, growth, harvest, quality | R | R | R | R W | R* | R (harvest, plan) | R | W | R |
| Environment, control, equipment | R | R | R | R W | R* | - | R | W | R |
| Inventory, logistics, orders, sales, demand | R | R | R | R | - | R | R | W | R |
| Cost, intercompany transactions | R | R | R | - | - | - | R | W | R |
| Labour cost by group, asset balances | R | R | R W | - | - | - | R | W | R |
| Funding, fund use | R | R | R W | - | - | - | - | W | R |
| Monthly close | R | R | R, W new versions only | - | - | - | - | W | R |
| AI predictions and decisions | R | R | R | R | R* | R | R, W proposals only | | R |
| Inter-hub transfers | R | R | R | R | R* (either end) | R | R | W | R |
| Audit log | R | R | - | - | - | - | - | W (append) | R |

Corrections to facts are allowed only for the directors, and for the finance team in its own finance facts, and every change is written to `meta.audit_log` (who, when, old value, new value, reason). Nobody can update or delete the audit log.

## Where each rule is enforced

```mermaid
flowchart LR
  ID["IAM Identity Center<br/>user, groups, hub_id attribute"] --> PS["AWS permission sets<br/>design/iam/permission-sets/"]
  ID --> COG["Cognito / OAuth scopes<br/>design/api/*.yaml"]
  ID --> DBR["DB login role in a group<br/>+ sec.user_hub_scope"]
  PS --> AWSR["S3, Athena, QuickSight, KMS"]
  COG --> APIR["National and Global API"]
  DBR --> RLS["Row-level security<br/>on 14 fact tables"]
```

| Layer | Mechanism | Template |
|---|---|---|
| Organization | Service control policies | [`design/iam/scp/`](../../design/iam/scp/) |
| AWS account | IAM Identity Center permission sets, IAM roles, attribute-based conditions on `hub_id` | [`design/iam/permission-sets/`](../../design/iam/permission-sets/), [`design/iam/roles/`](../../design/iam/roles/) |
| Encryption | KMS key policies that always include the holdings roles | [`design/iam/resource-policies/`](../../design/iam/resource-policies/) |
| API | OAuth scopes per operation, hub match in the API authorizer | [`design/api/`](../../design/api/) |
| Database | Group roles, grants, row-level security by hub, IAM database authentication | [`design/sql/050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql) |
| Web | Staff portal and internal gateway: single sign-on, team and role from the directory, only the team's screens open, every access logged ([11](11-operational-systems.md), proposal) | |
| Site | Operator accounts on the control panel, IoT policy limited to the hub's own topics | [`design/iam/roles/edge-hub-iot-policy.json`](../../design/iam/roles/edge-hub-iot-policy.json) |

## Joiners, movers, leavers

| Event | Action | Effect |
|---|---|---|
| New hub manager | Add to group `kr-hub-managers`, set `hub_id = GJ-01` | Dashboards, files and warehouse rows for GJ-01 only |
| Manager moves hub | Change `hub_id` | Access moves with the attribute; no policy edits |
| Person leaves | Disable in IAM Identity Center | All AWS, API and database access ends at once |
| Site store replaced | Revoke old certificate, issue new one for the same thing name | Old unit can no longer connect |
| Quarterly | Access review exported from IAM Identity Center and `sec.user_hub_scope`, signed off by the country executive and sent to holdings | |
