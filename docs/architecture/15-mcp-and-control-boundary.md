# 15. MCP and control boundary

**Status:** principles set by the founder (2026-12-30). Rows marked "proposal" are details added to make them workable. No farm is operating and no control link exists yet.

**Data and knowledge are open. The right to operate is controlled.** Saessak keeps its public MCP (Model Context Protocol, the way an AI assistant asks a system questions) open to everyone and keeps equipment control closed. The two never share a server, a key or a network.

## Three levels of access

```mermaid
flowchart LR
  subgraph OPEN["1. Open: data and knowledge"]
    EXT["Any person or AI"] --> PUB["Public files and<br/>read-only MCP server"]
  end
  subgraph SIGN["2. Sign-in: run or change (later)"]
    USER["Known user"] --> SIM["Simulation runs on synthetic data<br/>sign-in, call limits, log"]
  end
  subgraph CLOSED["3. Closed: operation"]
    AI["Saessak AI"] -->|"proposal"| APR["Approval by a person"] --> STORE["Signed plan in<br/>the site store"] --> PLC["Controllers and safety devices<br/>at the hub"]
  end
```

There is no arrow from level 1 or 2 to level 3.

| Level | What it offers | Who | Protection | State |
|---|---|---|---|---|
| 1. Open | Field dictionary, growing standards, AI models and rules, documents, as files and through the read-only MCP server in [`context/`](../../context/) | Anyone, no account | Nothing to write to and nothing to run. The server runs on the reader's own computer, reads published files and holds no key | In use |
| 2. Sign-in | Running simulations on a Saessak server, or changing data in a test area | Named users | Sign-in, limits on calls and run time per user, a log of every call, and a separate account with synthetic data only. Results never become a plan or an AI decision | Not built. Needed before any such function is opened |
| 3. Closed | Proposals, approvals and plans for a real hub | Saessak staff and systems on the private network | Rights in [08](08-access-control.md), rules below | Designed, not built |

The [AI Experience](https://saessakholdings.com/experience/) page belongs to level 1: it calculates in the visitor's own browser with published synthetic data and calls no server.

**Place kept for later.** When Physical AI is connected, it gets its own internal MCP server or control API at level 3, separate from the public one. That server will offer reading and proposing only. It will not approve, and it will not send a command to a controller: commands go only through the signed plan in the site store ([12](12-physical-ai-execution.md)). It is not designed or built yet, and the public MCP server does not have to change when it comes.

## The seven rules

| No. | Rule | How the design enforces it | Still open |
|---|---|---|---|
| 1 | Outside MCP and the equipment control network are separate | The public MCP server reads published files only. The control network has no route to the internet, the office or the cloud; only the site store is next to it ([03](03-network.md)) | – |
| 2 | The right to read and the right to execute are separate | Four rights: read, propose, approve, execute. The AI's database role can add a proposal but cannot approve or change one ([`050_roles_and_rls.sql`](../../design/sql/050_roles_and_rls.sql)); the API scopes `ai.run` and `decision.approve` are never held by one client | – |
| 3 | Only allowed commands are executed | A list of commands per device type, each with limits. Checked by the platform before a plan is stored and again by the controller. A command that is not listed is refused, not passed on | The list itself, with the control vendor |
| 4 | AI alone never executes a dangerous command | The table below. While the models are in development a person decides on every proposal | Confirmation of the table |
| 5 | The result of every command is confirmed | Every command ends as Executed, Rejected, Failed or Timed out, with the value applied. No answer means the device state is read before anything is repeated. Where a sensor can show the effect, it is compared | Time-out per device type |
| 6 | The controllers at the hub can stop on their own | Emergency stop and interlocks sit in the PLCs and safety controllers. They work with MCP, the cloud, the network and the site store all switched off, and AI cannot reverse a stop | Test at the pilot |
| 7 | Every command and result is recorded | Proposal and approval in FACT-018; command and result in FACT-005 and FACT-023; refused commands too. The site store keeps the records until the platform has them | Fields for the reason of a rejection and for mode changes ([12](12-physical-ai-execution.md)) |

## Which commands need a person (proposal)

DIM-504 lets five decision types run without a person once their model is released: ENV, AMR_INPUT, LC_WAVE, LC_AMR_TASK and STORE_REPL. Rule 4 limits this to routine work.

| Kind | Examples | Person |
|---|---|---|
| Routine, after release | Set point inside the DIM-202 limits; order of floor-5 bundles; which AMR takes which task; wave plan; store replenishment | Not needed. The controller's own protection still applies |
| Dangerous, always | Restart after an emergency stop or a high-severity alarm; switching a protection or an alarm off; changing a limit; moving a lift or AMR while people are in its zone; starting sterilization or chemical treatment; change to AI mode | Always a person at the hub. AI cannot send these at all: they are not on its command list |

## Checks

`python -m pytest context/tests` confirms that every tool of the public MCP server is marked read-only, that the server uses no database, key or control library, that no tool writes, and that the API gives no scope that both proposes and approves.
