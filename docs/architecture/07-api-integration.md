# 07. API integration

**Status:** design for review, version 0.6, last updated 2027-01-01 (first version 2026-12-20). No hub is in operation yet.

Every system exchanges data with the platform through the National and Global APIs. A third, the Sales Intake API, is the public door for homepage orders and Toss events. The first two are system-to-system interfaces: a hub's site store, a POS, an AI job or the holding company calls them with machine credentials. No conversational AI is involved, so there is no per-token cost.

| API | Runs in | Spec | Used by |
|---|---|---|---|
| National Platform API | Each country's production account (Korea: Seoul) | [`design/api/national-platform-api.yaml`](../../design/api/national-platform-api.yaml) | Site stores of the hubs, stores and sales systems, AI pipeline, dashboards, holding company (read) |
| Sales Intake API | Public account in each country | [`design/api/sales-intake-api.yaml`](../../design/api/sales-intake-api.yaml) | Homepage order form, Toss Payments and Toss Place events ([14](14-toss-integration.md)) |
| Global Platform API | Global data account (London) | [`design/api/global-platform-api.yaml`](../../design/api/global-platform-api.yaml) | Holding company; country platforms pull standards |

All three are OpenAPI 3.1 and pass validation (`openapi-spec-validator`).

## Who calls what

```mermaid
flowchart LR
  E["Site store of a hub<br/>(mTLS + hub.ingest, hub.inbox)"] -->|"POST /hubs/{hub}/batches<br/>GET /hubs/{hub}/inbox<br/>POST .../ack"| N
  P["Order, finance and store POS servers<br/>(sales.write, sales.read)"] -->|"PUT /sales/pos-days/{store}/{date}<br/>POST /sales/transactions<br/>POST /orders<br/>GET /stock/available"| N
  AI["AI pipeline<br/>(ai.train, ai.run)"] -->|"POST /ai/training-views/.../snapshots<br/>POST /ai/models, /ai/runs<br/>POST /ai/predictions, /ai/decisions"| N
  PEOPLE["Directors, managers<br/>(decision.approve)"] -->|"GET /ai/decisions<br/>POST /ai/decisions/{id}/approval"| N
  FIN["Finance server<br/>(finance.write, finance.read)"] -->|"POST /finance/records/{factTable}<br/>POST /finance/closes/{entity}/{month}<br/>POST /finance/filing-packs"| N
  N["National Platform API"]
  UK["Holdings (UK)<br/>(global.read)"] -->|"any GET"| N
  N -->|"GET /standards/*"| GAPI["Global Platform API"]
  UK -->|"POST /standards/*, /decisions"| GAPI
```

## Contract rules

* **Field names are the dictionary's.** A record in a batch for FACT-009 uses the Fact Dictionary field names of `fact_harvest`. Senders use natural IDs (module ID, LOT ID, variety ID); the loader turns them into surrogate keys.
* **Idempotent uploads.** Each batch carries a `batchId` the sender generates. Sending it again is safe; the platform answers `DUPLICATE` and loads nothing twice.
* **Store days are replaced, not added.** `PUT /sales/pos-days/{storeId}/{date}` always carries the whole day so far with a rising version number; an older version is refused.
* **At most 10,000 records or 5 MB per call.** Larger batches go to S3 through a pre-signed URL (`POST /hubs/{hub}/upload-urls`) and are announced with `objectKey`.
* **Asynchronous load.** `202 Accepted` means stored safely in the raw zone. Validation results are at `GET /hubs/{hub}/batches/{id}`.
* **Errors as RFC 9457 problem details.** Record-level errors list the record index, field and reason.
* **Versioned path.** Breaking changes go to `/v2`; `/v1` stays for at least 12 months.
* **Time.** All timestamps ISO 8601 with offset. `date_key` is the local calendar date of the hub.
* **Money.** Local amount plus ISO 4217 currency code; USD is added by the platform.

## How AI connects

The AI pipeline is a client of the API like any other, with its own scopes:

| Step | Endpoint | Writes |
|---|---|---|
| Freeze training data | `POST /ai/training-views/{viewId}/snapshots` | Parquet snapshot in the ML bucket (views AI-01 to AI-06 of the dictionary) |
| Register a trained model | `POST /ai/models` | DIM-501 model version |
| Run a model | `POST /ai/runs` | DIM-506 run |
| Store predictions | `POST /ai/predictions` | FACT-017 |
| Propose decisions | `POST /ai/decisions` | FACT-018, status PENDING (Pending in the warehouse) |
| Human approval | `POST /ai/decisions/{id}/approval` | Status APPROVED or REJECTED; approved ones go to the hub inbox |
| Execution feedback | Site store `POST /hubs/{hub}/inbox/{id}/ack` | Execution status on FACT-018 and FACT-005 |

Because predictions, decisions and execution results are separate facts, the platform can always answer: what the model predicted, what it proposed, what a person approved, what the hub actually did, and what happened next.

An outside AI service (for example a weather-based demand model from a partner) would connect with a client and a scope of its own that stores predictions only (scope to be added when the first one is planned). It gets neither `ai.run`, which can propose decisions, nor `decision.approve`. A client that can propose never holds the scope that approves.

The public MCP (Model Context Protocol) server is not a client of this API. It reads the published context files and holds no key. What is open, what needs a sign-in and what stays closed is set out in [15](15-mcp-and-control-boundary.md).

## Finance calls

The finance server sends totals, never the pay or registration number of a person ([18](18-finance-and-accounting.md), proposal).

| Step | Endpoint | Writes |
|---|---|---|
| Send labour totals, funding, payments, asset balances | `POST /finance/records/{factTable}` | FACT-043 to FACT-046 |
| Close a month | `POST /finance/closes/{entityId}/{month}` | FACT-047, a new close version, status OPEN |
| Approve the close | `POST /finance/closes/{entityId}/{month}/approval` | Status CLOSED; the person who made the version cannot approve it |
| Make a filing pack | `POST /finance/filing-packs` | Totals of one filing, entity and period; the finance server adds the details and compares them |

## Push channel to hubs

The inbox is delivered by MQTT through AWS IoT Core on `saessak/{country}/hub/{hubId}/inbox/{type}`, with QoS 1 and persistent sessions so messages wait while a hub is offline. `GET /hubs/{hub}/inbox?since=` is the fallback after a long outage. Each hub's certificate allows only its own topics ([IoT policy](../../design/iam/roles/edge-hub-iot-policy.json)).

| Message type | Created by | Typical approver |
|---|---|---|
| PRODUCTION_PLAN | Approved allocation | Production director |
| TRANSFER_ORDER | Approved inter-hub transfer | Production director |
| SETPOINT_CHANGE | Approved environment adjustment | Hub manager or production director; for a released model, none inside the DIM-202 limits (DIM-504) |
| RECIPE_RELEASE | Holdings recipe release, loaded by the country | Quality director |
| AI_DECISION | Any other approved decision | By decision type |
| MASTER_DATA | Change to a dimension the hub uses | |

## Authentication

| Caller | Method |
|---|---|
| Site store of a hub | Mutual TLS with the hub's X.509 certificate (issued by AWS IoT Core) plus an OAuth token; the authorizer checks that the certificate's hub matches `{hubId}` in the path |
| Stores, sales systems, AI pipeline | OAuth 2.0 client credentials from the country's Amazon Cognito user pool; one client per system |
| People (dashboards, approvals) | Sign-in through IAM Identity Center, OAuth authorization code flow |
| Holding company | `global.read` scope from a client in the global account, trusted by every country's user pool |

Gateways: Amazon API Gateway (REST) with AWS WAF, usage plans per client, and request logging to CloudWatch and log-archive.
