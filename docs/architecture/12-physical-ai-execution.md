# 12. Physical AI execution and control

**Status:** draft proposal (2026-12-29). The founder's direction: Physical AI works by **store, then execute**. Approved plans and the knowledge the machines need are written to a fast on-site store first; the Physical AI layer reads from that store and carries the work out. The founder named High Bandwidth Flash (HBF) as the store. On 2026-12-30 the founder added that there is no server at the hubs: each hub keeps its equipment controllers, safety devices and this small store, and Saessak Holdings Korea is the decision point for every store. Everything else in this document is a proposal.

This document brings together what [01](01-overview.md), [03](03-network.md), [04](04-olap-data-model.md) (sections 2.3, 2.4 and 2.6), [06](06-process-flows.md) and [07](07-api-integration.md) already say about AI reaching machines, and adds the execution store and the rules around it.

## Principles

* **The data warehouse is never in the control path.** The OLAP warehouse and the AI models in the cloud plan and learn; they never drive a lift, an AMR or a valve in real time. The national platform writes approved plans to the site store; the controllers at the hub read them and act.
* **Store, then execute.** A machine never waits on the network or on the cloud. It executes only what has already been written, checked and stamped valid in the on-site execution store.
* **Safety is outside AI.** Emergency stop, interlocks, overload and collision protection stay in the PLCs and dedicated controllers. Nothing in the execution store can switch them off ([04](04-olap-data-model.md) section 2.3).
* **A command and its execution are two records.** The decision is FACT-018; what the machine actually did is FACT-005 (environment and devices) or FACT-023 (floor-5 lifts and AMR). Every command ends in one of Executed, Rejected, Failed or Timed out, with the value actually applied.
* **Only listed commands exist.** Each device type has a short list of commands it may receive. Anything else is refused, whoever sends it ([15](15-mcp-and-control-boundary.md)).
* **We define what, the control vendor defines how.** PLC tags, message formats and the control API come from the control vendor. This document states what the vendor's side must accept, check and report.

## Layers

The plan builder and the pre-write check together are the **command gate** of the system map ([17](17-system-map.md)): the only sender to hubs, run apart from the AI.

```mermaid
flowchart TB
  subgraph CLOUD["National platform, Saessak Holdings Korea: decision point for every hub"]
    OLAP[("OLAP warehouse<br/>dimensions, facts, history")]
    AI["AI decision engine<br/>predictions, planning rules"]
    APR["Approval<br/>person approves where DIM-504 requires"]
    PLAN["Plan builder<br/>turns approved decisions into plan packages"]
    CHK["Pre-write check<br/>limits, version, validity window"]
  end
  subgraph EXEC["Site store at each hub, no server"]
    PKG[("Plan packages and machine knowledge<br/>read-mostly; HBF structure (SSD for now)")]
    LOG[("State and execution log<br/>write-heavy; separate store")]
  end
  subgraph PAI["Physical AI execution, in the equipment controllers"]
    TP["Reads and orders the next tasks"]
    EX["Executors: AMR fleet, lifts,<br/>environment controllers"]
  end
  subgraph CTRL["Control vendor"]
    MW["Control middleware and control API"]
    PLC["PLCs and safety controllers<br/>emergency stop, interlocks"]
    DEV["Devices"]
  end
  OLAP --> AI --> APR --> PLAN --> CHK --> PKG
  PKG -- "read" --> TP --> EX --> MW --> PLC --> DEV
  DEV -- "sensors, status" --> PLC
  MW -- "result per command" --> LOG
  EX -- "state" --> LOG
  LOG -- "outbox" --> OLAP
```

| Layer | Where | Role | Owner |
| --- | --- | --- | --- |
| OLAP warehouse | National platform | History of production, environment, equipment and every decision; training data | Saessak |
| AI decision engine | National platform | Predicts and proposes decisions (FACT-017, FACT-018) | Saessak |
| Approval | Staff portal | A person approves decision types that require it (DIM-504 requires_human_approval; every type while the models are in development) | Team lead or hub manager |
| Plan builder and pre-write check | National platform | Turns approved decisions into plan packages; checks limits, version and validity before writing | Saessak |
| Execution store | Hub, a small unit in the control cabinet | Holds the packages that machines read and the state and log they write | Saessak specifies; hardware PLACEHOLDER |
| Physical AI execution | Hub, in the equipment controllers (AMR fleet, lift, environment) | Reads the next task from the store and puts tasks in order; AMR fleet, lifts, environment set-point execution | Saessak specifies; vendor implements |
| Control middleware, PLCs, safety | Hub | Real-time control, safety, interlocks; accepts or rejects each command | Control vendor |

## The execution store

The execution store is a small storage unit in the control cabinet of each hub, not a server. It is the only place the machines read their work from. Only the national platform writes plans to it; the hub writes only results and records.

| Part | Holds | Write pattern | Store |
| --- | --- | --- | --- |
| Plan packages | Approved work for a period: floor-5 dispatch order, AMR pick and put-away tasks, set-point schedules by control segment, wave plans | Written a few times a day, read constantly | HBF structure (SSD for now), as named by the founder: the store is laid out for High Bandwidth Flash, and SSDs are used until HBF is available for this use |
| Machine knowledge | Recipes in force (DIM-102) and set-point limits (DIM-202), layout and position map, AI models used on site (inference), safety envelopes | Written on change, read constantly | Same as plan packages |
| State and execution log | Current position and state of each machine, each command's result, alarms | Written many times per second | A separate store suited to constant writing, because flash wears with heavy writing |

Notes on High Bandwidth Flash, as of December 2026: first chips were taped out in 2026 with inference product samples expected in 2027, aimed at data-centre AI inference ([StorageReview](https://www.storagereview.com/news/sandisk-tapes-out-its-first-hbf-memory-die-targets-2027-for-inference-product-samples)). Use on site in a farm, its interface and price are not yet known (PLACEHOLDER). The design therefore defines the store by what it must do, so the medium can change without changing anything above or below it.

## Plan package

A plan package is the unit written to the store and read by the machines.

| Field | Meaning |
| --- | --- |
| Package ID and version | One ID per package; a new version replaces the old one, never edits it |
| Decision IDs | The FACT-018 decisions it carries out, so every executed command points back to its decision |
| Scope | Hub, module, control segment, machines |
| Valid from, valid until | The window in which it may be executed |
| Preconditions | What must be true at the moment of execution: recipe version in force, machine available, LOT in the expected position, no open alarm of a given severity |
| Steps | Ordered tasks or set-point changes, each with its limit |
| Fallback | What to do if a step fails or a precondition is false: retry, skip, hold, or hand to a person |
| Checksum and signature | The machine refuses a package that is damaged or not signed by the national platform |

## Lifecycle of an AI command

```mermaid
sequenceDiagram
  participant AI as AI engine
  participant P as Person
  participant H as National platform
  participant S as Site store
  participant X as Physical AI
  participant C as Controller
  AI->>P: proposal (FACT-018 Pending)
  P->>H: approved (or not required)
  H->>H: check limits, version, validity
  H->>S: write plan package
  X->>S: read next step
  X->>X: check preconditions now
  X->>C: command
  C-->>X: Executed / Rejected / Failed / Timed out, value applied
  X->>S: write result to log
  S-->>AI: result via outbox to OLAP (FACT-005, FACT-023)
```

1. **Propose.** The AI engine writes a decision (FACT-018, approval_status Pending). It never sets any other approval status.
2. **Approve.** Where DIM-504 requires it, a person approves or rejects in the staff portal. After release, the platform's approval step, not the AI, marks the types that need no person as Auto-approved.
3. **Check and write.** The national platform checks each step against the list of allowed commands, the limits in force (DIM-202) and the package version, signs the package and writes it to the store of the hub concerned.
4. **Check again just before acting.** The executor re-checks the preconditions at the moment of execution, not only when the package was written. If the situation has changed (recipe version, machine down, LOT moved, alarm open), the step is not executed and the fallback applies.
5. **Execute.** The executor sends the command through the control vendor's API. The controller decides whether and how to execute it.
6. **Report.** Every command ends in one of four results with the value applied and the response time, written to the log and sent by the outbox to the OLAP (FACT-005 or FACT-023, with decision_id). Where a sensor can show the effect, the reading is compared with the value applied; a difference raises an alarm.

## Failure, time-out and expiry

| Case | Rule (proposal) |
| --- | --- |
| Rejected by the controller (limit or interlock) | Do not retry the same command. Record Rejected; tell the hub manager if the decision type requires approval |
| Failed | Retry once if the fallback allows; then hold that step and tell the operator |
| Timed out (no answer within the time set per device type, PLACEHOLDER) | Read the device state before any retry, so a command is never applied twice; then as Failed |
| Package expired | Not executed. The machine keeps the last safe state; the environment stays on the recipe in force |
| Network down | Nothing changes for the machines: they read from the store. New packages wait on the national platform; when the stored plan ends, the environment stays on the recipe in force and the operator can work in manual mode at the control panel ([06](06-process-flows.md) section 5) |
| Store unavailable | Machines finish the current step and stop at a safe point; the PLC keeps the environment on its last set points |

## What AI may change, by machine

| Machine | AI may change | AI may not change |
| --- | --- | --- |
| Environment (HVAC, lighting, irrigation) per control segment | Set point inside DIM-202 lower and upper limit; schedule within the day | Limits themselves; safety cut-outs |
| Floor-5 lifts and stacking station | Order of bundles and start time | Speed, load limits, door and interlock logic |
| Floor-5 AMR | Which AMR goes to which column and rows, order of runs, charging rotation | Speed limits, zone access, collision protection, emergency stop |
| Logistics center AMR | Pick and put-away order, wave timing inside the cut-off | Zone access, safety stop |
| Descent and harvest | Nothing in real time; only the plan (which shafts descend when) | Descent mechanics and their protection |

## Operating modes

DIM-203 has three modes: manual, automatic and AI.

| Change | Who | When |
| --- | --- | --- |
| AI to automatic | Executor itself, or hub manager | Package expired, store unavailable, repeated failures, or an alarm of high severity |
| Automatic to manual | Hub manager or operator on site | Maintenance, investigation, emergency |
| Manual or automatic to AI | Hub manager | Only when no high-severity alarm is open and a valid package exists |
| Any mode to emergency stop | Anyone on site, or the PLC by itself | Always; AI cannot reverse it |

Every mode change is recorded with who, when and why (PLACEHOLDER: a mode-change record is not yet in the dictionary; see open points).

## What the control vendor's side must provide

These are requirements; the format is the vendor's.

* Accept a command addressed to a device (DIM-205) or a control segment (DIM-016) with a decision ID.
* Answer every command with Executed, Rejected, Failed or Timed out, the value applied and the reason for a rejection.
* Report device state and alarms (DIM-206) on change.
* Refuse any command that is not on the device type's list, or is outside the limits loaded from DIM-202, whatever its source.
* Keep safety functions independent of the command interface: emergency stop and interlocks work with the site store, the network, the cloud and every MCP server switched off.

## Open points

| Point | Proposed |
| --- | --- |
| Execution store hardware | HBF structure (SSD for now) (PLACEHOLDER: size, price) |
| Package and version fields in the data | Add plan package ID and version to FACT-018 and FACT-005 or FACT-023 when the design is confirmed |
| Mode-change record | A small fact for mode changes (who, when, from, to, reason) |
| List of allowed commands per device type | Drawn up with the control vendor from the table "What AI may change, by machine" |
| Reason for a rejection | Kept in the site store's control log; a field for it in FACT-005 and FACT-023 is still to be added |
| Time-out per device type | Set with the control vendor |
| Validity window per package type | Set per decision type (for example, a set-point schedule for one day, a floor-5 dispatch order for one descent cycle) |
| Models running on site | Which models run on site for inference and how a new version is rolled out to the store |
