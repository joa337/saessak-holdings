# 03. Network design

**Status:** design for review, version 0.6, last updated 2027-01-02 (first version 2026-12-20). No hub is in operation yet.

## Principles

* **The hub runs without the internet.** Control traffic (PLC, sensors, actuators) never leaves the hub. The internet link carries data up and plans down, and can be lost for days without stopping production.
* **Private links only.** Hubs reach AWS over encrypted Site-to-Site VPN into a private network. Nothing on the farm floor is reachable from the internet.
* **Separate zones by risk.** Control equipment, the site store, office PCs, CCTV and guest Wi-Fi are separate networks with a firewall between them.
* **Same template at every hub.** IP plan, VLANs and firewall rules are identical except for the hub number, so a new hub is a copy.

## Decisions

**Decided by the founder (2026-12-30):** there is no server at the hubs. The national platform at Saessak Holdings Korea controls every region and is the decision point for what is written to every site store. Each hub keeps only its equipment controllers, its safety devices and a small Physical AI store that holds approved plans and records for a while. The store follows the HBF (High Bandwidth Flash) structure, with SSD (solid-state drives) used for now. Nothing is in operation yet. This replaces the hub server decision of 2026-12-29.

Hubs connect to the national platform over a national private network. Whether it uses encrypted VPN over two ordinary lines (the design below) or carrier leased lines is not yet decided. The recommendation is to start Gongju on VPN and add a private line from the third hub, keeping VPN as backup; the options are compared in [11](11-operational-systems.md). Because decisions are made nationally, the link matters more than before: two providers and an LTE or 5G backup at every hub are part of the minimum.

## Four zones

Set by the founder (2027-01-02): the internet sees shared data and a limited API; the business zone holds the team servers; the data zone holds OLAP and AI; the control zone holds PLCs, sensors, AMR and lifts and is never reachable from the internet. Inside the country platform, the business and data zones are separate subnets joined only by the integration API. The drawing below shows both in one private network. Plans reach a hub only from the command gate ([17](17-system-map.md)).

## National picture (Korea)

```mermaid
flowchart LR
  subgraph HUBS["9 hubs (on-premises)"]
    H1["GJ-01 Gongju<br/>site store + firewall"]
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
| Stores and kitchens | HTTPS on the internet. Store tills talk only to Toss; Toss sends store sale events to the public API ([14](14-toss-integration.md)). Kitchens use the staff portal | Small sites; no VPN hardware to maintain, and no store holds a key to the platform |
| Country to global | S3 replication and cross-account role access over the AWS backbone | No public internet, no VPN to maintain between regions |
| People | IAM Identity Center sign-in to dashboards and the API (browser, HTTPS) | No VPN for office users |

## Inside a hub

```mermaid
flowchart TB
  ISP1["ISP A"] --- FW
  ISP2["ISP B"] --- FW
  LTE["LTE/5G router"] --- FW
  FW["Hub firewall / VPN gateway<br/>(HA pair)"]
  FW --- DMZ["VLAN 50 Site store<br/>Physical AI store unit"]
  DMZ --- OT["VLAN 10 Control (OT)<br/>PLCs, shaft drives, HVAC, lighting,<br/>irrigation, sensor gateways"]
  FW --- OFF["VLAN 30 Office<br/>PCs, printers, handheld scanners"]
  FW --- CCTV["VLAN 40 CCTV<br/>cameras + local recorder<br/>(no route out)"]
  FW --- GUEST["VLAN 60 Guest Wi-Fi<br/>(internet only)"]
  FW --- MGMT["VLAN 90 Management<br/>switch, firewall, UPS admin"]
```

| Zone | VLAN | Example subnet (Gongju, hub 01) | Can talk to | Cannot talk to |
|---|---|---|---|---|
| Control (OT) | 10 | 10.101.10.0/24 | Site store only (Modbus TCP, OPC UA, MQTT) | Internet, office, cloud |
| Office | 30 | 10.101.30.0/24 | Staff portal and platform dashboards (HTTPS), internet | Control zone |
| CCTV | 40 | 10.101.40.0/24 | Local recorder | Anything else; never leaves the site |
| Site store | 50 | 10.101.50.0/24 | Control zone; AWS over the VPN; IoT Core over TLS | Internet in general |
| Guest | 60 | 10.101.60.0/24 | Internet | Every internal zone |
| Management | 90 | 10.101.90.0/24 | Network devices | |

IP plan: hub `n` in Korea uses `10.(100+n).0.0/16` (Gongju 101, Namwon 102, and so on), AWS Korea uses `10.20.0.0/16` (prod) and `10.21.0.0/16` (staging). The next country takes `10.30.0.0/16` and its own hub range, so no ranges overlap when countries are linked later.

## Site store

There is no server at a hub. A small storage unit sits in the control cabinet next to the equipment controllers. It is the Physical AI store of [12](12-physical-ai-execution.md).

| Part | Role |
| --- | --- |
| Plan part: HBF structure (SSD for now) | Approved plan packages, recipes and limits in force. Written by the national platform, read by the controllers |
| Record part (separate storage for constant writing) | Machine state, command results, recent readings and records waiting to be sent |
| Built-in link function | Receives plans from AWS IoT Core, holds the hub's X.509 certificate, sends waiting records and marks them sent only after the platform acknowledges them |

The local tables (inbox, outbox, control log) are in [`design/sql/070_edge_hub.sql`](../../design/sql/070_edge_hub.sql). In file names, certificates and API names, "edge" now means this unit. Whether the unit runs PostgreSQL or a smaller embedded database is open.

Plans are shown on the control panel screen at the hub and on the staff portal. The record part is sized for at least **14 days without any link**: records wait there and are sent in order when the link returns. How long raw sensor readings stay at the site is PLACEHOLDER, because a small unit may not hold the 90 days planned for the earlier server. The unit has a battery or UPS for a clean stop.

## Security on the wire

* All traffic is encrypted: IPsec for VPN, TLS 1.2 or higher (1.3 preferred) for HTTPS and MQTT.
* Each site store has its own certificate. The certificate's thing name (`edge-GJ-01`) decides which hub it may write for; a stolen certificate from one hub cannot write data for another ([IoT policy](../../design/iam/roles/edge-hub-iot-policy.json)).
* AWS services are reached through VPC endpoints (S3, API Gateway, Secrets Manager, KMS) so platform traffic stays off the public internet.
* VPC Flow Logs, Transit Gateway Flow Logs and firewall logs go to log-archive.
