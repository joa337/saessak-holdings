"""The public MCP server stays read-only and apart from equipment control (docs/architecture/15-mcp-and-control-boundary.md)."""
import ast
import asyncio
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'context'))
import mcp_server  # noqa: E402

SRC = open(mcp_server.__file__, encoding='utf-8').read()


def test_every_tool_is_read_only():
    tools = asyncio.run(mcp_server.mcp.list_tools())
    assert {t.name for t in tools} == {'overview', 'list_tables', 'describe_table', 'search_fields', 'growing_standard', 'ai_model'}
    assert all(t.annotations.read_only_hint and t.annotations.destructive_hint is False for t in tools)


def test_server_has_no_way_to_write_or_to_reach_operation():
    mods = {(n.module if isinstance(n, ast.ImportFrom) else a.name).split('.')[0] for n in ast.walk(ast.parse(SRC)) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    assert mods == {'json', 'os', 'urllib', 'mcp'}   # no database, message, control or process library
    assert set(re.findall(r"environ\.get\('(\w+)'", SRC)) == {'SAESSAK_CONTEXT'}   # no key or password
    opens = [n for n in ast.walk(ast.parse(SRC)) if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'open']
    assert opens and all(len(n.args) == 1 and 'mode' not in {k.arg for k in n.keywords} for n in opens)


def test_no_api_operation_accepts_both_proposing_and_approving():
    api = yaml.safe_load(open(os.path.join(ROOT, 'design', 'api', 'national-platform-api.yaml'), encoding='utf-8'))
    use = {}
    for path in api['paths'].values():
        for op in path.values():
            if isinstance(op, dict) and 'operationId' in op:
                use[op['operationId']] = {s for sec in op.get('security', []) for v in sec.values() for s in v}
    assert use['proposeDecisions'] == {'ai.run'} and use['approveDecision'] == {'decision.approve'}
    assert not [k for k, v in use.items() if {'ai.run', 'decision.approve'} <= v]
