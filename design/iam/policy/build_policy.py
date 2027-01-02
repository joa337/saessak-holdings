"""Turns iam_policy.json into design/sql/proposed/061_iam_policy_data.sql and the tables of docs/architecture/20-identity-and-access.md.

python design/iam/policy/build_policy.py           write both
python design/iam/policy/build_policy.py --check   fail if either is out of date
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = json.load(open(os.path.join(HERE, 'iam_policy.json'), encoding='utf-8'))
SQL = os.path.join(ROOT, 'design', 'sql', 'proposed', '061_iam_policy_data.sql')
DOC = os.path.join(ROOT, 'docs', 'architecture', '20-identity-and-access.md')


def enters(code, server):
    """May this role sign in to this server at all?"""
    r, s = P['roles'][code], P['servers'][server]
    who = s.get('enter', [])
    return bool(r['rights']) if who == '*' else code in who


def check():
    """The policy must be consistent before anything is written."""
    tables = [t for a in P['areas'].values() for t in a['tables']]
    assert len(tables) == len(set(tables)), 'a table is in two areas'
    for who in list(P['roles'].values()):
        assert set(who['rights']) <= set(P['areas'])
        assert all(set(r) <= set(P['rights']) for r in who['rights'].values())
        assert not who.get('approve') or 'V' in who['rights']['ai_output']
        assert who['part'] in ('GROUP', 'BUSINESS', 'BOTH', 'FARM', 'PLATFORM', 'OUTSIDE')
        assert who['approver'] is None or who['approver'] in P['roles']
    for s in P['servers'].values():
        assert bool(s['people']) == bool(s.get('enter')) and (s.get('enter') in (None, '*') or set(s['enter']) <= set(P['roles']))
        assert set(s['people']) | set(s['service']) <= set(P['areas'])
    ai = P['servers']['ai']
    assert not any('V' in r or 'C' in r for m in ('people', 'service') for r in ai[m].values()), 'the AI server may not approve or correct'
    assert not P['servers']['web_api']['people'] and not P['servers']['web_api']['service']
    out = [s for k, s in P['servers'].items() if s.get('audience') == 'OUTSIDE']
    assert all(r == 'R' for s in out for r in s['people'].values()) and not any(s['service'] for s in out), 'the outside AI only reads, and only for a signed-in customer'
    daily = ('purchasing', 'kitchen', 'logistics', 'sales', 'store', 'commercial')
    assert all(r['rights'].get(a, 'R') == 'R' for r in P['roles'].values() if r['part'] == 'GROUP' for a in daily), 'group management reads the businesses, it does not enter their records'
    shut = {a for a, x in P['areas'].items() if x.get('korea_only')}
    assert not any(shut & set(r['rights']) for r in P['roles'].values() if r['part'] == 'FARM'), 'the farming corporation has no role for customers, orders, deliveries or kitchens'
    assert not any(shut & (set(s['people']) | set(s['service'])) for s in P['servers'].values() if s['company'] == 'APC')
    assert all(s in P['servers'] and P['servers'][s]['people'] for ss in P['extracts'].values() for s in ss)
    # every right of a role can be used on at least one server
    for code, r in P['roles'].items():
        for area, rights in r['rights'].items():
            for x in rights:
                assert any(x in s['people'].get(area, '') and enters(code, k) for k, s in P['servers'].items()), f'{code}: {area} {x} has no server'


def sql():
    q = lambda v: 'NULL' if v is None else "'" + str(v).replace("'", "''") + "'"
    o = ['-- GENERATED FILE. Do not edit by hand.', '-- Source: design/iam/policy/iam_policy.json (version %s, %s)' % (P['version'], P['date']), '-- Generator: design/iam/policy/build_policy.py', '',
         'BEGIN;', 'DELETE FROM iam.server_door; DELETE FROM iam.extract; DELETE FROM iam.server_right; DELETE FROM iam.role_right; DELETE FROM iam.role_decision; DELETE FROM iam.role_conflict; DELETE FROM iam.area_table; DELETE FROM iam.hidden_column;']

    def ins(table, cols, rows, conflict=''):
        o.append(f'INSERT INTO iam.{table} ({cols}) VALUES\n  ' + ',\n  '.join('(' + ', '.join(q(v) if not isinstance(v, bool) else str(v).upper() for v in r) + ')' for r in rows) + conflict + ';')
    ins('setting', 'name, value', [('country_party', 'ENT-KR'), ('session_minutes_person', P['session_minutes']['PERSON']), ('session_minutes_system', P['session_minutes']['SYSTEM']),
                                  ('strong_rights', ','.join(P['strong_sign_in_rights'])), ('own_company_writes', ','.join(P['own_company_writes'])), ('policy_version', P['version'])], ' ON CONFLICT (name) DO UPDATE SET value = EXCLUDED.value')
    ins('area', 'area_code, area_name, korea_only', [(k, a['name'], bool(a.get('korea_only'))) for k, a in P['areas'].items()], ' ON CONFLICT (area_code) DO UPDATE SET area_name = EXCLUDED.area_name, korea_only = EXCLUDED.korea_only')
    ins('area_table', 'table_name, area_code, row_rule, correctable, counterparty_reads, owner_reads_held', [(t, k, P['table_rules'].get(t, a['rule']), t not in P['never_corrected'], t not in P['owner_only'], t not in P['held_closed_to_owner']) for k, a in P['areas'].items() for t in a['tables']])
    ins('role', 'role_code, role_name, scope_kind, approver_role, approver_role_apc', [(k, r['name'], r['scope'], r['approver'], r.get('approver_apc')) for k, r in P['roles'].items()],
        ' ON CONFLICT (role_code) DO UPDATE SET role_name = EXCLUDED.role_name, scope_kind = EXCLUDED.scope_kind, approver_role = EXCLUDED.approver_role, approver_role_apc = EXCLUDED.approver_role_apc')
    ins('role_right', 'role_code, area_code, right_code', [(k, a, x) for k, r in P['roles'].items() for a, rr in r['rights'].items() for x in rr])
    ins('role_decision', 'role_code, decision_type_code, right_code', [(k, d, x) for k, r in P['roles'].items() for f, x in (('propose', 'P'), ('approve', 'V')) for d in r.get(f, [])])
    ins('role_conflict', 'role_a, role_b, reason', P['conflicts'])
    ins('server', 'server_code, server_name, db_login, audience, company_kind', [(k, s['name'], s['login'], s.get('audience', 'STAFF'), s['company']) for k, s in P['servers'].items()], ' ON CONFLICT (server_code) DO UPDATE SET server_name = EXCLUDED.server_name, audience = EXCLUDED.audience, company_kind = EXCLUDED.company_kind')
    ins('server_right', 'server_code, mode, area_code, right_code', [(k, m.upper(), a, x) for k, s in P['servers'].items() for m in ('people', 'service') for a, rr in s[m].items() for x in rr])
    ins('server_door', 'server_code, role_code', [(k, c) for k in P['servers'] for c in P['roles'] if enters(c, k)])
    ins('extract', 'extract_name, server_code', [(x, s) for x, ss in P['extracts'].items() for s in ss])
    ins('hidden_column', 'server_code, table_name, column_name', [(s, t, c) for s, d in P['hidden_columns'].items() for t, cs in d.items() for c in cs])
    o += ['COMMIT;', '', '-- Tables that stay closed to everyone but the holding company are listed here', 'SELECT * FROM iam.apply_policies();', '']
    return '\n'.join(o)


def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


def blocks():
    A = P['areas']
    sp = lambda r: ' '.join(r) if r else '-'
    scope = {'GROUP': 'Group', 'COUNTRY': 'Korea and its farming corporations', 'KOREA': 'Saessak Holdings Korea only', 'COMPANY': 'One company: Korea or one farming corporation', 'APC': 'One farming corporation (hub)', 'SITE': 'One site (logistics center, kitchen)', 'STORE': 'One store', 'CUSTOMER': 'One customer'}
    part = {'GROUP': 'Group management', 'BUSINESS': 'Business operation', 'BOTH': 'Each company', 'FARM': 'Farming corporation', 'PLATFORM': 'Platform', 'OUTSIDE': 'Outside the two companies'}
    groups = [('company-wide roles', [k for k, r in P['roles'].items() if r['scope'] in ('COUNTRY', 'KOREA', 'COMPANY') and r['rights']]),
              ('roles of one hub, site, store or customer', [k for k, r in P['roles'].items() if r['scope'] not in ('COUNTRY', 'KOREA', 'COMPANY', 'GROUP') and r['rights']])]
    b = {'extracts': table(['Extract', 'Called from'], [['`serve.%s`' % x, ', '.join(P['servers'][s]['name'] for s in ss)] for x, ss in P['extracts'].items()]),
         'doors': table(['Server', 'Roles that may sign in'], [[s['name'], 'Every staff role with a right' if s['enter'] == '*' else ', '.join(P['roles'][c]['name'] for c in s['enter'])] for s in P['servers'].values() if s.get('enter')]),
         'owners': table(['Server', 'Belongs to', 'Run by', 'Accountable', 'Whose records', 'What the other company sees'], [[s[x] for x in ('name', 'owner', 'operator', 'accountable', 'records', 'other_company')] for s in P['servers'].values()]),
         'areas': table(['Area', 'Holds', 'Tables', 'Row rule', 'Farming corporation'], [[a['name'], a['about'], str(len(a['tables'])), a['rule'], 'closed' if a.get('korea_only') else 'by role'] for a in A.values()]),
         'roles': table(['Role', 'Part', 'Works for', 'Given by approval of', 'Decisions it may approve'], [[r['name'], part[r['part']], scope[r['scope']], P['roles'][r['approver']]['name'] if r['approver'] else 'Appointment as director', ', '.join(r.get('approve', [])) or ('Monthly close' if 'V' in r['rights'].get('finance', '') else '-')] for r in P['roles'].values()]),
         'servers': table(['Area'] + [s['name'] for k, s in P['servers'].items() if s['people']], [[a['name']] + [sp(s['people'].get(k, '')) for s in P['servers'].values() if s['people']] for k, a in A.items()]),
         'services': table(['Server', 'Reads', 'Adds', 'Proposes'], [[s['name']] + [', '.join(A[a]['name'] for a, r in s['service'].items() if x in r) or '-' for x in 'RAP'] for s in P['servers'].values()]),
         'conflicts': table(['Role', 'Not together with', 'Why'], [[P['roles'][a]['name'], 'Any other role' if c == '*' else P['roles'][c]['name'], w] for a, c, w in P['conflicts']])}
    b['matrix'] = '\n\n'.join(f'**{t[0].upper() + t[1:]}**\n\n' + table(['Area'] + [P['roles'][k]['name'] for k in ks], [[a['name']] + [sp(P['roles'][k]['rights'].get(c, '')) for k in ks] for c, a in A.items()]) for t, ks in groups)
    return b


def doc(text):
    for k, v in blocks().items():
        text, n = re.subn(rf'(<!-- policy:{k} -->\n).*?(\n<!-- /policy:{k} -->)', lambda m: m[1] + v + m[2], text, flags=re.S)
        assert n == 1, k
    return text


if __name__ == '__main__':
    check()
    want = {SQL: sql()}
    if os.path.exists(DOC):
        want[DOC] = doc(open(DOC, encoding='utf-8').read())
    stale = [p for p, t in want.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
    if '--check' in sys.argv:
        sys.exit(f'out of date: {stale}' if stale else 0)
    for p in stale:
        open(p, 'w', encoding='utf-8').write(want[p])
    print('written:', [os.path.relpath(p, ROOT) for p in stale] or 'nothing to change')
