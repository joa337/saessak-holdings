"""Read-only MCP (Model Context Protocol) server over the public context files.

    pip install "mcp>=2"
    python context/mcp_server.py                 reads the files next to this script
    SAESSAK_CONTEXT=https://saessakholdings.com/context/ python context/mcp_server.py    reads the published files

There is no tool that writes, and none that reaches a machine or the operating database.
Keep it that way: equipment control never belongs in this server (docs/architecture/15-mcp-and-control-boundary.md).
"""
import json
import os
import urllib.request

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

BASE = os.environ.get('SAESSAK_CONTEXT', os.path.dirname(os.path.abspath(__file__)))
mcp = MCPServer('saessak-context', instructions='Read-only context about Saessak Holdings vertical farms: field dictionary, growing standards, AI models. All numbers are synthetic planning data, not farm measurements. Say so when you quote them. This server cannot run a simulation, change data or control equipment.')
READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False)
_cache = {}


def load(name):
    if name not in _cache:
        if BASE.startswith('https://'):
            with urllib.request.urlopen(BASE.rstrip('/') + '/' + name, timeout=20) as r:
                _cache[name] = json.load(r)
        else:
            with open(os.path.join(BASE, name), encoding='utf-8') as f:
                _cache[name] = json.load(f)
    return _cache[name]


def reply(**x):
    return {'notice': load('index.json')['notice'], **x}


@mcp.tool(annotations=READ_ONLY)
def overview() -> dict:
    """What Saessak Holdings is, which context files exist and which hubs are planned."""
    return load('index.json')


@mcp.tool(annotations=READ_ONLY)
def list_tables(kind: str = '') -> dict:
    """All tables of the data model. kind: dimension, fact or support; empty for all."""
    return reply(tables=[{k: t[k] for k in ('id', 'name', 'kind', 'one_row_is')} for t in load('dictionary.json')['tables'] if kind in ('', t['kind'])])


@mcp.tool(annotations=READ_ONLY)
def describe_table(table: str) -> dict:
    """Every field of one table with meaning, unit and value class. table: ID such as FACT-009 or name such as Fact_Harvest."""
    for t in load('dictionary.json')['tables']:
        if table.lower() in (t['id'].lower(), t['name'].lower()):
            return reply(table=t)
    return reply(error=f'No table {table}. Use list_tables.')


@mcp.tool(annotations=READ_ONLY)
def search_fields(text: str) -> dict:
    """Find fields whose name or meaning contains every word of the text."""
    words = text.lower().split()
    hits = [dict(table=t['id'], table_name=t['name'], **f) for t in load('dictionary.json')['tables'] for f in t['fields'] if words and all(w in (f['name'] + ' ' + f.get('meaning', '')).lower() for w in words)]
    return reply(count=len(hits), fields=hits[:40])


@mcp.tool(annotations=READ_ONLY)
def growing_standard(variety: str = '') -> dict:
    """Cycle, module class, seed rate and recipe setpoints of a variety. Empty lists all varieties."""
    V = load('growing_standards.json')
    if not variety:
        return reply(varieties=[{k: v[k] for k in ('variety_id', 'variety', 'crop', 'module_class', 'cycle_days')} for v in V['varieties']])
    m = [v for v in V['varieties'] if variety.lower() in (v['variety_id'] + ' ' + v['variety'] + ' ' + v['crop']).lower()]
    return reply(status=V['status'], varieties=m[:5]) if m else reply(error=f'No variety matches {variety}.')


@mcp.tool(annotations=READ_ONLY)
def ai_model(code: str = '') -> dict:
    """What the Saessak AI predicts and decides, with test results and safety boundaries. code: for example YIELD or ALLOC; empty lists all."""
    A = load('ai_models.json')
    if not code:
        return reply(predictions=[{k: p[k] for k in ('prediction', 'name', 'status')} for p in A['predictions']], decisions=[{k: d[k] for k in ('decision', 'name')} for d in A['decisions']], limits=A['limits'])
    m = [x for x in A['predictions'] + A['decisions'] if code.upper() in (x.get('prediction'), x.get('decision'))]
    return reply(metric_meaning=A['metric_meaning'], status_meaning=A['status_meaning'], result=m[0]) if m else reply(error=f'No prediction or decision type {code}.')


if __name__ == '__main__':
    mcp.run()
