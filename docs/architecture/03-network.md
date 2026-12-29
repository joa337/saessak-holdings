# 03. Network design

## Principles

* **The hub runs without the internet.** Control traffic (PLC, sensors, actuators) never leaves the hub. The internet link carries data up and plans down, and can be lost for days without stopping production.
* **Private links only.** Hubs reach AWS over encrypted Site-to-Site VPN into a private network. Nothing on the farm floor is reachable from the internet.
* **Separate zones by risk.** Control equipment, the edge server, office PCs, CCTV and guest Wi-Fi are separate networks with a firewall between them.
* **Same template at every hub.** IP plan, VLANs and firewall rules are identical except for the hub number, so a new hub is a copy.

## Decided by the founder (2026-12-29)

Every hub has its own hub server. Hub servers are managed at country level and connected over a private network. Whether that private network uses encrypted VPN over two ordinary lines (the design below) or carrier leased lines is not yet decided. The recommendation is to start Gongju on VPN and add a private line from the third hub, keeping VPN as backup; the options are compared in [11](11-operational-systems.md).

## National picture (Korea)

```mermaid
flowchart LR
  subgraph HUBS["9 hubs (on-premises)"]
    H1["GJ-01 Gongju<br/>edge server + firewall"]
    H2["NW-01 Namwon"]
    H3["SJ-01, GY-01, MY-01,<br/>HS-01, PJ-01, PC-01, YJ-01"]
  end
  subgraph SITES["Other sites"]
    LC["Logistics centers"]
    ST["Stores (POS)"]
    CK["Central kitchen, bakery"]
  end
  subgraph AWS["AWS Seoul ap-northeast-2"]
    TGW["Transit Gateway<br/>(network-kr account)"]
    subgraph VPC["kr-prod VPC 10.20.0.0/16"]
      APIGW["API Gateway<br/>(private + public with WAF)"]
      IOT["IoT Core<br/>(MQTT, mTLS)"]
      APP["Ingest and loaders<br/>(Lambda / ECS)"]
      DB[("Aurora PostgreSQL")]
      S3[("S3 country lake<br/>via gateway endpoint")]
    end
  end
  subgraph UK["AWS London eu-west-2"]
    GL[("Global lake")]
  end
  H1 -- "IPsec VPN x2 (two ISPs)" --> TGW
  H2 -- "IPsec VPN x2" --> TGW
  H3 -- "IPsec VPN x2" --> TGW
  H1 -. "LTE/5G backup" .-> IOT
  LC -- "VPN" --> TGW
  ST -- "HTTPS (TLS 1.3, OAuth)" --> APIGW
  CK -- "HTTPS" --> APIGW
  TGW --> VPC
  S3 -- "S3 replication over AWS backbone" --> GL
```

| Link | Technology | Why |
|---|---|---|
| Hub to AWS | Two IPsec VPN tunnels per connection (AWS Site-to-Site VPN), terminating on the Transit Gateway; two separate ISPs at the hub | A tunnel or ISP can fail without loss. Transit Gateway lets every hub reach the platform but not each other unless a route allows it |
| Hub backup | LTE/5G router, MQTT over TLS straight to AWS IoT Core | Alarms and the inbox keep flowing if both fixed lines fail; bulk batches wait in the outbox |
| Logistics centers | Same VPN pattern as hubs | They run warehouse scanners and dispatch against the platform all day |
| Stores and kitchens | HTTPS to API Gateway on the internet, OAuth client credentials, AWS WAF | Small sites, POS vendors already speak HTTPS; no VPN hardware to maintain |
| Country to global | S3 replication and cross-account role access over the AWS backbone | No public internet, no VPN to maintain between regions |
| People | IAM Identity Center sign-in to dashboards and the API (browser, HTTPS) | No VPN for office users |

## Inside a hub

```mermaid
flowchart TB
  ISP1["ISP A"] --- FW
  ISP2["ISP B"] --- FW
  LTE["LTE/5G router"] --- FW
  FW["Hub firewall / VPN gateway<br/>(HA pair)"]
  FW --- DMZ["VLAN 50 Edge DMZ<br/>edge server (2 nodes)"]
  DMZ --- OT["VLAN 10 Control (OT)<br/>PLCs, shaft drives, HVAC, lighting,<br/>irrigation, sensor gateways"]
  FW --- OFF["VLAN 30 Office<br/>PCs, printers, handheld scanners"]
  FW --- CCTV["VLAN 40 CCTV<br/>cameras + local recorder<br/>(no route out)"]
  FW --- GUEST["VLAN 60 Guest Wi-Fi<br/>(internet only)"]
  FW --- MGMT["VLAN 90 Management<br/>switch, firewall, UPS admin"]
```

| Zone | VLAN | Example subnet (Gongju, hub 01) | Can talk to | Cannot talk to |
|---|---|---|---|---|
| Control (OT) | 10 | 10.101.10.0/24 | Edge server only (Modbus TCP, OPC UA, MQTT) | Internet, office, cloud |
| Office | 30 | 10.101.30.0/24 | Edge server web UI (HTTPS), internet, platform dashboards | Control zone |
| CCTV | 40 | 10.101.40.0/24 | Local recorder | Anything else; never leaves the site |
| Edge DMZ | 50 | 10.101.50.0/24 | Control zone; AWS over the VPN; IoT Core over TLS | Internet in general |
| Guest | 60 | 10.101.60.0/24 | Internet | Every internal zone |
| Management | 90 | 10.101.90.0/24 | Network devices | |

IP plan: hub `n` in Korea uses `10.(100+n).0.0/16` (Gongju 101, Namwon 102, and so on), AWS Korea uses `10.20.0.0/16` (prod) and `10.21.0.0/16` (staging). The next country takes `10.30.0.0/16` and its own hub range, so no ranges overlap when countries are linked later.

## Edge server

Two small industrial servers in a cluster (one active, one standby) with a UPS that covers at least 30 minutes and a clean shutdown.

| Component | Role |
|---|---|
| Control gateway (OPC UA / Modbus / MQTT broker) | Talks to the PLCs and sensor gateways on the control VLAN |
| Time-series store (PostgreSQL with TimescaleDB, or similar) | Keeps raw sensor readings for 90 days on site |
| Edge database (PostgreSQL, [`design/sql/070_edge_hub.sql`](../../design/sql/070_edge_hub.sql)) | Local copy of master data, outbox, inbox, control log |
| AWS IoT Greengrass v2 | Runs the sync components, holds the hub's X.509 certificate, delivers MQTT messages, updates software from the cloud |
| Sync agent | Builds fact batches from the outbox every minute, uploads them, marks them sent only after the platform acknowledges them |
| Local operator UI | Shows the inbox (plans, setpoint changes, AI proposals) for the operator to accept or reject; works offline |

Storage is sized for at least **14 days without any link**: everything waits in the outbox and is sent in order when the link returns.

## Security on the wire

* All traffic is encrypted: IPsec for VPN, TLS 1.2 or higher (1.3 preferred) for HTTPS and MQTT.
* Each edge server has its own certificate. The certificate's thing name (`edge-GJ-01`) decides which hub it may write for; a stolen certificate from one hub cannot write data for another ([IoT policy](../../design/iam/roles/edge-hub-iot-policy.json)).
* AWS services are reached through VPC endpoints (S3, API Gateway, Secrets Manager, KMS) so platform traffic stays off the public internet.
* VPC Flow Logs, Transit Gateway Flow Logs and firewall logs go to log-archive.
