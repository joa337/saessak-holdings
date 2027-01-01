# Public context

Everything an outside reader, or an outside AI, needs to understand Saessak data: what each table and field means, how each variety is planned to grow, and what the Saessak AI predicts and decides.

| File | Content |
|---|---|
| [`index.json`](https://saessakholdings.com/context/index.json) | Start here |
| [`dictionary.json`](https://saessakholdings.com/context/dictionary.json) | 86 dimensions, 47 facts and 6 support tables: meaning, unit and value class of every field |
| [`growing_standards.json`](https://saessakholdings.com/context/growing_standards.json) | 20 varieties: cycle, recipe setpoints, allowed ranges (barley, oat and wheat for bread are named only, without setpoints) |
| [`ai_models.json`](https://saessakholdings.com/context/ai_models.json) | 11 prediction types, 13 decision types, test results, safety boundaries |

All numbers are synthetic or planning values, and every file says so. Customer, employee and supplier records are not included.

## Three ways to use it

1. **Open the links.** They work now, in a browser or from any program. This is the read-only API (application programming interface) for the time being: fixed files, no key needed.
2. **Give an AI the address** `https://saessakholdings.com/llms.txt`. It lists the files in a form AI tools can follow.
3. **Run the MCP server.** MCP (Model Context Protocol) lets an AI assistant ask questions of the data instead of reading whole files. It runs on the user's own computer:

```
pip install "mcp>=2"
SAESSAK_CONTEXT=https://saessakholdings.com/context/ python context/mcp_server.py
```

Entry for an assistant's MCP settings:

```json
{"mcpServers": {"saessak": {"command": "python", "args": ["context/mcp_server.py"], "env": {"SAESSAK_CONTEXT": "https://saessakholdings.com/context/"}}}}
```

Tools: `overview`, `list_tables`, `describe_table`, `search_fields`, `growing_standard`, `ai_model`. None of them writes, and none reaches a machine or the operating database.

**Open data, closed control.** Data and knowledge here are open to anyone. The right to operate a farm is not: equipment control sits on a separate, closed network that no public tool can reach. Emergency stop and safety interlocks work at the hub without MCP or the cloud. See [MCP and control boundary](../docs/architecture/15-mcp-and-control-boundary.md).

**Not available yet:** an MCP address that others can connect to without installing anything, and an API that answers from live operating data. Both need a server; this site only serves files. Running simulations on our server or changing data will need a sign-in and have call limits when it opens.

Rebuild after any change to the dictionary, master data or models: `python context/build_context.py`.
