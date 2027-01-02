"""The IAM rules against a real PostgreSQL 16 filled with a simulated run.

python -m pytest design/iam/tests -q
Needs PostgreSQL 16 binaries (PG_BIN, default /usr/lib/postgresql/16/bin) and the simulator's requirements. Takes about a minute.
SAESSAK_SQLITE=<file> uses an existing simulator database instead of a new 2-day run.
"""
import csv
import glob
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('SAESSAK_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # tree with 000-050 and the simulator
SQLDIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'sql', 'proposed')                                # tree with 060 and 061
BIN = os.environ.get('PG_BIN', '/usr/lib/postgresql/16/bin')
POL = json.load(open(os.path.join(os.path.dirname(HERE), 'policy', 'iam_policy.json'), encoding='utf-8'))
AREA = {t: a for a, d in POL['areas'].items() for t in d['tables']}
RULE = {t: POL['table_rules'].get(t, d['rule']) for d in POL['areas'].values() for t in d['tables']}


class Db:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix='iamtest')
        self.env = dict(os.environ, PGHOST=self.dir, PGPORT='5599', PGDATABASE='postgres', PGUSER='postgres', PGOPTIONS='-c client_min_messages=warning')
        self.root = os.getuid() == 0
        if self.root:
            shutil.chown(self.dir, 'postgres')
        self.sh(f'{BIN}/initdb -D {self.dir}/d -U postgres -A trust >/dev/null')
        self.sh(f"{BIN}/pg_ctl -D {self.dir}/d -w -o '-k {self.dir} -p 5599 -c listen_addresses= -c fsync=off' -l {self.dir}/log start >/dev/null")

    def sh(self, cmd):
        subprocess.run(['su', 'postgres', '-c', cmd] if self.root else ['sh', '-c', cmd], check=True, cwd='/')

    def run(self, sql, user='postgres', ok=True):
        p = subprocess.run(['psql', '-qAtX', '-v', 'ON_ERROR_STOP=1', '-U', user], input=sql, env=self.env, capture_output=True, text=True)
        if ok and p.returncode:
            raise AssertionError(p.stderr[:600])
        return p.stdout.strip() if ok else (p.returncode, p.stdout.strip(), p.stderr)

    def file(self, path):
        p = subprocess.run(['psql', '-qX', '-v', 'ON_ERROR_STOP=1', '-f', path], env=self.env, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[:600]

    def stop(self):
        self.sh(f'{BIN}/pg_ctl -D {self.dir}/d -m immediate stop >/dev/null')
        shutil.rmtree(self.dir, ignore_errors=True)


def value(ty, v):
    if v is None or v == '':
        return None
    if ty == 'boolean':
        return 't' if str(v) in ('1', 'True', 'true') else 'f'
    if ty in ('bigint', 'integer'):
        try:
            return int(float(v))
        except ValueError:      # a code where the table has a number, for example source_decision_id: no access rule uses these
            return None
    return v.split(' | ')[0] if ty == 'jsonb' else v


def load(db, path):
    src = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    # Some codes of the simulator are longer than the column in 010 and 020 (for example equipment_id); widths are not what is tested here
    db.run("SET allow_system_table_mods = on; UPDATE pg_attribute SET atttypmod = -1 WHERE atttypid = 'varchar'::regtype AND attrelid IN (SELECT oid FROM pg_class WHERE relnamespace IN ('olap'::regnamespace, 'meta'::regnamespace))")
    cols = {}
    for line in db.run("SELECT table_schema||'.'||table_name, column_name, data_type FROM information_schema.columns WHERE table_schema IN ('olap','meta') ORDER BY ordinal_position").split('\n'):
        t, c, ty = line.split('|')
        cols.setdefault(t.split('.')[1], (t, {}))[1][c] = ty
    out = ['SET session_replication_role = replica;']
    for (name,) in src.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
        if name.lower() not in cols:
            continue
        full, c = cols[name.lower()]
        use = [r[1] for r in src.execute(f'PRAGMA table_info("{name}")') if r[1].lower() in c]
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator='\n')
        for row in src.execute('SELECT %s FROM "%s"' % (','.join(f'"{u}"' for u in use), name)):
            w.writerow([value(c[u.lower()], v) for u, v in zip(use, row)])
        out.append(f"COPY {full} ({','.join(u.lower() for u in use)}) FROM STDIN CSV;\n{buf.getvalue()}\\.")
    db.run('\n'.join(out) + '\n')


PARTY = {'COUNTRY': 'ENT-KR', 'KOREA': 'ENT-KR', 'COMPANY': 'ENT-KR', 'APC': 'ENT-APC-GJ', 'SITE': None, 'STORE': 'STR-GJ-001', 'CUSTOMER': None}


@pytest.fixture(scope='session')
def db():
    path = os.environ.get('SAESSAK_SQLITE')
    tmp = None
    if not path:
        tmp = tempfile.mkdtemp()
        subprocess.run([sys.executable, 'run_sim.py', '--days', '2', '--ai', 'on', '--out', tmp], cwd=os.path.join(ROOT, 'simulator'), check=True, capture_output=True)
        path = glob.glob(f'{tmp}/*/saessak_olap.sqlite')[0]
    d = Db()
    try:
        for f in sorted(glob.glob(os.path.join(ROOT, 'design', 'sql', '0[0-5]*.sql'))):
            d.file(f)
        load(d, path)
        party_sql = os.path.join(ROOT, 'design', 'sql', 'proposed', '045_party.sql')
        if d.run("SELECT to_regclass('olap.dim_party') IS NULL") == 't':        # from field dictionary v0.9 on, the register and the owners are part of the data
            d.file(party_sql if os.path.exists(party_sql) else os.path.join(HERE, 'party_fixture.sql'))
        d.file(os.path.join(HERE, 'exchange_fixture.sql'))
        for f in glob.glob(os.path.join(ROOT, 'design', 'sql', '080_*.sql')):
            d.file(f)
        d.file(os.path.join(SQLDIR, '060_iam.sql'))
        d.file(os.path.join(SQLDIR, '061_iam_policy_data.sql'))
        party = dict(PARTY)
        q = "SELECT party_id FROM olap.dim_party p JOIN olap.dim_site s USING (site_key) WHERE s.location_key = 3 AND s.site_type = '%s'"
        party['logistics'], party['kitchen'] = d.run(q % 'Logistics center'), d.run(q % 'Central kitchen')
        party['CUSTOMER'] = d.run("SELECT p.party_id FROM olap.fact_order o JOIN olap.dim_party p ON p.party_key = o.counter_party_key WHERE p.party_type = 'CUSTOMER' GROUP BY 1 ORDER BY count(*) DESC, 1 LIMIT 1")
        d.party = party
        d.who = {}
        sql = []
        for i, (code, r) in enumerate([(c, r) for c, r in POL['roles'].items() if r['scope'] != 'GROUP'], 1):
            pid = f'P-{i:03d}'
            pa = party[r['scope']] or party['kitchen' if code.startswith('kitchen') else 'logistics']
            d.who[code] = (pid, pa)
            sql.append(f"INSERT INTO iam.principal (principal_id, kind, directory_id, employee_key) VALUES ('{pid}', 'PERSON', 'test-{code}', {i});"
                       f"INSERT INTO iam.assignment (principal_id, role_code, party_key, requested_by, approved_by, reason) SELECT '{pid}', '{code}', party_key, 'BOOT', 'BOOT', 'test' FROM olap.dim_party WHERE party_id = '{pa}';")
        for pid, kind, server, pa in [('J-AI', 'JOB', 'ai', 'ENT-KR'), ('J-AI-GJ', 'JOB', 'ai', 'ENT-APC-GJ'), ('J-AI-PJ', 'JOB', 'ai', 'ENT-APC-PJ'), ('M-CMD', 'MACHINE', 'command', 'ENT-APC-GJ'), ('M-CMD-LC', 'MACHINE', 'command', 'ENT-KR'), ('M-EDGE-GJ', 'MACHINE', 'ingest', 'ENT-APC-GJ'), ('J-ORDER', 'JOB', 'order_payment', 'ENT-KR')]:
            sql.append(f"INSERT INTO iam.principal (principal_id, kind, directory_id, home_server) VALUES ('{pid}', '{kind}', 'test-{pid}', '{server}');"
                       f"INSERT INTO iam.assignment (principal_id, party_key, requested_by, approved_by, reason) SELECT '{pid}', party_key, 'BOOT', 'BOOT', 'test' FROM olap.dim_party WHERE party_id = '{pa}';")
        d.run('\n'.join(sql))
        d.tables = [x.split('|') for x in d.run("SELECT n.nspname, c.relname, EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = c.oid AND attname = 'counter_party_key')::int + 2 * EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = c.oid AND attname = 'holder_party_key')::int FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace JOIN iam.area_table a ON a.table_name = c.relname WHERE n.nspname IN ('olap','meta') AND c.relkind IN ('r','p') AND NOT c.relispartition ORDER BY 2").split('\n')]
        yield d
    finally:
        d.stop()
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def login(server):
    return POL['servers'][server]['login']


def token(db, principal, server, strong=False):
    return db.run(f"SELECT iam.open_session('{principal}', '{server}', {strong}, 'test')", login('permission'))


def ask(db, principal, server, sql, strong=False, reason='', ok=True, tok=None):
    """One request, the way a server makes it. Returns the output after the begin_request line."""
    tok = tok if tok is not None else token(db, principal, server, strong)
    r = db.run(f"BEGIN; SELECT iam.begin_request('{tok}', 'test', '{reason}');\n{sql};\nCOMMIT;", login(server), ok)
    return r.split('\n', 1)[1] if ok and '\n' in r else ('' if ok else r)


def first_server(area, right):
    return [k for k, s in POL['servers'].items() if right in s['people'].get(area, '')]


def expected(db, t, schema, counter, party, rights_ok, own_company):
    """Counted as the owner of the database, from the party tree and the policy file, without the IAM functions."""
    if not rights_ok:
        return '0'
    mine = f"(SELECT descendant_key FROM olap.party_tree JOIN olap.dim_party ON party_key = ancestor_key WHERE party_id = '{party}')"
    if own_company:      # the company with its sites and stores, without the companies it owns
        mine = f"(SELECT party_key FROM olap.dim_party WHERE party_id = '{party}' OR (legal_entity_key IS NULL AND parent_party_key = (SELECT party_key FROM olap.dim_party WHERE party_id = '{party}')))"
    rule = RULE[t]
    country = party == 'ENT-KR'
    w = {'shared': 'true', 'company': f'legal_entity_key IN (SELECT legal_entity_key FROM olap.dim_party WHERE party_key IN {mine})', 'country': str(country).lower(), 'customer': 'true' if country else f'customer_key IN (SELECT customer_key FROM olap.dim_party WHERE party_key IN {mine})',
         'party': ('(holder_party_key IS NULL AND owner_party_key IN %s)' % mine if t in POL['held_closed_to_owner'] else f'owner_party_key IN {mine}') + (f' OR counter_party_key IN {mine}' if int(counter) & 1 and t not in POL['owner_only'] else '') + (f' OR holder_party_key IN {mine}' if int(counter) & 2 else '')}[rule]
    if t == 'fact_inter_hub_transfer' and party.startswith('ENT-APC-'):
        w += ''.join(f" OR {e}_location_key IN (SELECT location_key FROM olap.dim_location WHERE hub_id LIKE '{party[-2:]}-%')" for e in ('from', 'to'))
    return f"(SELECT count(*) FROM {schema}.{t} WHERE {w})"


def compare(db, principal, party, server, rights, own_company=False):
    """Rows seen on every table of the warehouse against the expected number."""
    if party.startswith('ENT-APC'):
        rights = {a: r for a, r in rights.items() if not POL['areas'][a].get('korea_only')}
    want = db.run('SELECT ' + ', '.join(expected(db, t, s, c, party, 'R' in rights.get(AREA[t], ''), own_company) for s, t, c in db.tables)).split('|')
    can = set(db.run(f"SELECT relname FROM pg_class c JOIN iam.area_table ON table_name = relname WHERE has_table_privilege('{login(server)}', c.oid, 'SELECT') OR has_any_column_privilege('{login(server)}', c.oid, 'SELECT')").split('\n'))
    got = ask(db, principal, server, 'SELECT ' + ', '.join(f'(SELECT count(*) FROM {s}.{t})' if t in can else '0' for s, t, _ in db.tables)).split('|')
    bad = [(t, w, g) for (_, t, _), w, g in zip(db.tables, want, got) if w != g]
    assert not bad, f'{principal} on {server}: {bad[:5]}'
    return sum(map(int, got))


def test_policy_files_are_up_to_date():
    subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'policy', 'build_policy.py'), '--check'], check=True)


def test_every_table_is_covered(db):
    assert db.run('SELECT left_closed FROM iam.apply_policies()') == 'olap.party_tree: in no area'      # read only inside the IAM functions
    null_owner = [t for s, t, _ in db.tables if RULE[t] == 'party' and db.run(f'SELECT count(*) FROM olap.{t} WHERE owner_party_key IS NULL') != '0']
    assert not null_owner
    types = {d for r in POL['roles'].values() for d in r.get('approve', [])}
    assert types == set(db.run('SELECT decision_type_code FROM olap.dim_decision_type').split('\n'))   # every kind of decision has an approver


@pytest.mark.parametrize('role', [c for c, r in POL['roles'].items() if r['scope'] != 'GROUP'])
def test_each_role_on_each_server_sees_exactly_its_rows(db, role):
    pid, party = db.who[role]
    for server, s in POL['servers'].items():
        both = {a: [x for x in r if x in s['people'].get(a, '')] for a, r in POL['roles'][role]['rights'].items()}
        outside = s.get('audience') == 'OUTSIDE'
        if s.get('audience', 'STAFF') != 'ANY' and outside != (POL['roles'][role]['scope'] == 'CUSTOMER'):
            both = {}                                       # customers use the outside door, staff the staff door
        if s.get('enter', []) != '*' and role not in s.get('enter', []):
            both = {}                                       # not on the list of the server's door
        company = 'APC' if party.startswith('ENT-APC') else 'KOREA'
        if s['company'] not in (None, company) and POL['roles'][role]['scope'] not in ('COUNTRY', 'CUSTOMER'):
            both = {}                                       # a server of one company does not open for the other company's people
        if not any(set(x) - set(POL['strong_sign_in_rights']) for x in both.values()):
            assert token(db, pid, server) == ''        # refused at the door
            continue
        compare(db, pid, party, server, both, POL['roles'][role]['scope'] in ('KOREA', 'COMPANY'))


@pytest.mark.parametrize('pid,server,party', [('J-AI', 'ai', 'ENT-KR'), ('J-AI-GJ', 'ai', 'ENT-APC-GJ'), ('M-CMD', 'command', 'ENT-APC-GJ'), ('M-CMD-LC', 'command', 'ENT-KR'), ('J-ORDER', 'order_payment', 'ENT-KR')])
def test_jobs_and_machines_see_only_their_servers_part(db, pid, server, party):
    if server == 'command':
        db.run("UPDATE olap.fact_ai_decision SET approval_status = 'Pending'")
        assert ask(db, pid, server, 'SELECT count(*) FROM olap.fact_ai_decision') == '0'     # nothing approved, nothing to see
        db.run("UPDATE olap.fact_ai_decision SET approval_status = 'Approved'")
    compare(db, pid, party, server, POL['servers'][server]['service'], True)


def test_same_question_to_the_ai_different_answers(db):
    q = 'SELECT (SELECT count(*) FROM olap.fact_harvest), (SELECT count(DISTINCT location_key) FROM olap.fact_harvest), (SELECT count(*) FROM olap.fact_cost), (SELECT count(*) FROM olap.fact_order)'
    a = {r: [int(x) for x in ask(db, db.who[r][0], 'ai', q).split('|')] for r in ('country_executive', 'hub_manager', 'finance_team', 'store_staff')}
    print(a)
    assert a['country_executive'][1] == 9 and a['hub_manager'][1] == 1 and 0 < a['hub_manager'][0] < a['country_executive'][0]
    assert a['hub_manager'][2] == a['hub_manager'][3] == 0 and a['finance_team'][2] > 0
    assert a['store_staff'][0] == a['store_staff'][2] == 0


def test_finance_servers_open_for_finance_people_only(db):
    for role, server in (('hub_manager', 'finance_apc'), ('production_staff', 'finance_apc'), ('store_staff', 'finance_korea'), ('logistics_lead', 'finance_korea'), ('sales_manager', 'finance_korea')):
        assert token(db, db.who[role][0], server) == ''
    assert token(db, db.who['finance_team'][0], 'finance_korea')


def test_outside_ai_and_staff_ai_are_two_doors(db):
    c, e = db.who['direct_customer'][0], db.who['country_executive'][0]
    assert token(db, c, 'ai') == '' and token(db, e, 'ai_external') == ''
    assert 0 < int(ask(db, c, 'ai_external', 'SELECT count(*) FROM olap.fact_order')) < 1000
    assert ask(db, c, 'ai_external', 'SELECT count(DISTINCT customer_key) FROM olap.fact_order') == '1'
    for sql in ('SELECT 1 FROM olap.fact_harvest', 'SELECT 1 FROM olap.fact_cost', 'SELECT freight_cost_usd FROM olap.fact_logistics'):
        assert 'permission denied' in ask(db, c, 'ai_external', sql, ok=False)[2]


def test_books_of_the_two_companies_stay_apart(db):
    k = lambda p: db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{p}'")
    kr, gj = k('ENT-KR'), k('ENT-APC-GJ')
    for pid, party in (('P-GJFIN', gj), ('P-GJCEO', gj)):
        role = 'finance_team' if pid == 'P-GJFIN' else 'farming_corporation_executive'
        db.run(f"INSERT INTO iam.principal (principal_id, kind, directory_id) VALUES ('{pid}', 'PERSON', 'test-{pid}'); INSERT INTO iam.assignment (principal_id, role_code, party_key, requested_by, approved_by, reason) VALUES ('{pid}', '{role}', {party}, 'BOOT', 'BOOT', 'test')")
    q = 'SELECT DISTINCT owner_party_key FROM olap.fact_cost'
    fin = db.who['finance_team'][0]
    assert ask(db, fin, 'finance_korea', q) == kr and ask(db, 'P-GJFIN', 'finance_apc', q) == gj
    deal = 'SELECT count(*) FROM olap.fact_intercompany_transaction'                # a deal between the two is one record both can read
    both = db.run(f'{deal} WHERE owner_party_key = {gj} OR counter_party_key = {gj}')
    assert ask(db, 'P-GJFIN', 'finance_apc', deal) == both != '0' and int(ask(db, fin, 'finance_korea', deal)) >= int(both)
    put = lambda i, o: f"INSERT INTO olap.fact_cost (cost_sk, cost_entry_id, date_key, owner_party_key) VALUES ({i}, 'T{i}', 20270101, {o})"
    ask(db, 'P-GJFIN', 'finance_apc', put(980001, gj))
    assert token(db, 'P-GJFIN', 'finance_korea') == token(db, fin, 'finance_apc') == ''        # each finance team has its own server
    for who, server, other in (('P-GJFIN', 'finance_apc', kr), (fin, 'finance_korea', gj)):
        assert 'row-level security' in ask(db, who, server, put(980002, other), ok=False)[2]
    exe = db.who['country_executive'][0]
    if db.run("SELECT to_regclass('olap.fact_management_account') IS NOT NULL") == 't':
        for i, o in ((1, gj), (2, kr)):
            db.run(f"INSERT INTO olap.fact_management_account (management_account_sk, owner_party_key, close_status) VALUES ({i}, {o}, 'OPEN')")
        for who in (exe, 'P-GJCEO'):
            ask(db, who, 'finance_korea' if who == exe else 'finance_apc', "UPDATE olap.fact_management_account SET close_status = 'CLOSED'", strong=True, reason='close')
            assert db.run('SELECT string_agg(close_status, \',\' ORDER BY management_account_sk) FROM olap.fact_management_account') == ('OPEN,CLOSED' if who == exe else 'CLOSED,CLOSED')
    with pytest.raises(AssertionError, match='two companies are kept by two people'):
        db.run(f"INSERT INTO iam.assignment (principal_id, role_code, party_key, requested_by, approved_by, reason) VALUES ('{fin}', 'finance_team', {gj}, 'BOOT', 'BOOT', 'test')")


def test_no_token_wrong_server_expired_or_disabled_means_no_rows(db):
    pid = db.who['country_executive'][0]
    n = 'SELECT count(*) FROM olap.fact_harvest'
    assert db.run(n, login('ai')) == '0'
    assert ask(db, pid, 'ai', n, tok='guess') == '0'
    t = token(db, pid, 'finance_korea')
    assert int(ask(db, pid, 'finance_korea', n, tok=t)) > 0
    assert ask(db, pid, 'ai', n, tok=t) == '0'                          # a stolen token is useless on another server
    db.run("UPDATE iam.session SET expires_at = now() - interval '1 second'")
    assert ask(db, pid, 'finance_korea', n, tok=t) == '0'
    t = token(db, pid, 'finance_korea')
    db.run("SELECT iam.disable_principal('%s', 'left the company')" % pid, login('permission'))
    assert ask(db, pid, 'finance_korea', n, tok=t) == '0' and token(db, pid, 'finance_korea') == ''
    db.run(f"UPDATE iam.principal SET status = 'ACTIVE' WHERE principal_id = '{pid}'")


def test_doors_that_stay_shut(db):
    for server in POL['servers']:
        for sql in ('SELECT 1 FROM olap.fact_environment_2027_01 LIMIT 1', 'DELETE FROM olap.fact_harvest', 'SELECT token_hash FROM iam.session', "INSERT INTO iam.role_right VALUES ('store_staff','cost','R')"):
            rc, _, err = db.run(sql, login(server), ok=False)
            assert rc and 'permission denied' in err, (server, sql, err)
        if server != 'permission':
            assert 'permission denied' in db.run("SELECT iam.open_session('P-001','ai')", login(server), ok=False)[2]
    assert 'permission denied' in db.run('SELECT 1 FROM olap.fact_harvest', login('permission'), ok=False)[2]     # the permission server reads no business data
    assert 'permission denied' in db.run('SELECT 1 FROM olap.dim_crop', login('web_api'), ok=False)[2]            # the public web server cannot reach the warehouse
    for g in ('grp_ai_service', 'grp_hub_manager', 'grp_country_executive', 'grp_ingest_service'):
        assert 'permission denied' in db.run(f'SET ROLE {g}; SELECT 1 FROM olap.fact_harvest', ok=False)[2]       # the wide groups of 050 are closed
    total = db.run('SELECT count(*) FROM olap.fact_harvest')
    assert db.run('SET ROLE grp_global_reader; SELECT count(*) FROM olap.fact_harvest').split('\n')[-1] == total  # the holding company always reads


def test_decisions_propose_approve_command(db):
    T = {c: k for k, c in (x.split('|') for x in db.run('SELECT decision_type_key, decision_type_code FROM olap.dim_decision_type').split('\n'))}
    own = {k: db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{v}'") for k, v in {'kr': 'ENT-KR', 'gj': 'ENT-APC-GJ', 'pj': 'ENT-APC-PJ', 'kitchen': db.party['kitchen']}.items()}
    put = lambda i, typ, o, st='Pending', by='NULL': f"INSERT INTO olap.fact_ai_decision (ai_decision_sk, decision_id, decision_type_key, owner_party_key, approval_status, approved_by_key) VALUES ({i}, 'T{i}', {T[typ]}, {own[o]}, '{st}', {by})"
    ask(db, 'J-AI-GJ', 'ai', put(900001, 'ENV', 'gj'))
    ask(db, 'J-AI-PJ', 'ai', put(900002, 'ENV', 'pj'))
    ask(db, 'J-AI', 'ai', put(900003, 'ALLOC', 'kr'))
    hub, hubkey = db.who['hub_manager'][0], db.who['hub_manager'][0][2:].lstrip('0')
    lead, leadkey = db.who['logistics_lead'][0], db.who['logistics_lead'][0][2:].lstrip('0')
    own['lc'] = db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{db.party['logistics']}'")
    rls = lambda r: r[0] != 0 and ('row-level security' in r[2] or 'permission denied' in r[2])
    assert rls(ask(db, 'J-AI', 'ai', put(900008, 'ENV', 'gj'), ok=False)) and rls(ask(db, 'J-AI-GJ', 'ai', put(900009, 'ALLOC', 'kr'), ok=False))   # two AI jobs, one per company
    assert rls(ask(db, 'J-AI-GJ', 'ai', put(900004, 'ENV', 'gj', 'Approved', '1'), ok=False))                         # the AI cannot approve
    assert rls(ask(db, hub, 'ai', put(900005, 'ENV', 'pj'), ok=False))                                             # nor propose through the AI for another hub
    assert rls(ask(db, hub, 'ai', put(900006, 'ALLOC', 'gj'), ok=False))                                           # nor a kind that is not theirs
    ask(db, hub, 'ai', put(900007, 'ENV', 'gj'))
    yes = lambda i, by=hubkey: f"UPDATE olap.fact_ai_decision SET approval_status = 'Approved', approved_by_key = {by} WHERE ai_decision_sk = {i}"
    st = lambda i: db.run(f'SELECT approval_status FROM olap.fact_ai_decision WHERE ai_decision_sk = {i}')
    assert ask(db, 'M-CMD', 'command', 'SELECT count(*) FROM olap.fact_ai_decision WHERE ai_decision_sk > 900000') == '0'
    ask(db, hub, 'production_shipping', yes(900001), reason='ok')
    assert st(900001) == 'Pending'                                                                                 # no fresh strong sign-in
    rc = ask(db, hub, 'production_shipping', yes(900001, 999), strong=True, reason='ok', ok=False)
    assert rls(rc)                                                                                                 # not in another person's name
    for i in (900002, 900003):
        ask(db, hub, 'production_shipping', yes(i), strong=True, reason='ok')
        assert st(i) == 'Pending'                                                                                  # other hub, other kind
    ask(db, hub, 'production_shipping', yes(900001), strong=True, reason='within limits')
    assert st(900001) == 'Approved'
    assert rls(ask(db, hub, 'ai', yes(900007), strong=True, reason='ok', ok=False))                                # approval never goes through the AI server
    assert ask(db, 'M-CMD', 'command', 'SELECT ai_decision_sk FROM olap.fact_ai_decision WHERE ai_decision_sk > 900000') == '900001'
    # a robot task in the logistics center: approved by its lead, sent with Korea's machine identity, invisible to the farming corporation's
    ask(db, 'J-AI', 'ai', put(900010, 'LC_AMR_TASK', 'lc'))
    ask(db, hub, 'production_shipping', yes(900010), strong=True, reason='ok')
    assert st(900010) == 'Pending'
    ask(db, lead, 'logistics_center', yes(900010, leadkey), strong=True, reason='ok')
    assert st(900010) == 'Approved'
    sent = 'SELECT string_agg(ai_decision_sk::text, \',\') FROM olap.fact_ai_decision WHERE ai_decision_sk > 900000'
    assert ask(db, 'M-CMD-LC', 'command', sent) == '900010' and ask(db, 'M-CMD', 'command', sent) == '900001'
    log = db.run("SELECT changed_by, reason FROM meta.audit_log WHERE table_name = 'fact_ai_decision' AND record_key = 900001 AND field_name = 'approval_status'")
    assert log == f'{hub}|within limits'


def test_writing_stays_inside_the_party(db):
    gj, pj = (db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = 'ENT-APC-{h}'") for h in ('GJ', 'PJ'))
    put = lambda i, o: f'INSERT INTO olap.fact_environment (environment_sk, date_key, owner_party_key) VALUES ({i}, 20270101, {o})'
    ask(db, 'M-EDGE-GJ', 'ingest', put(990000001, gj))
    assert 'row-level security' in ask(db, 'M-EDGE-GJ', 'ingest', put(990000002, pj), ok=False)[2]
    assert ask(db, 'M-EDGE-GJ', 'ingest', 'SELECT 1', ok=True) == '1'
    assert 'permission denied' in ask(db, 'M-EDGE-GJ', 'ingest', 'SELECT 1 FROM olap.fact_environment', ok=False)[2]     # collects, does not read
    q = db.who['quality_director'][0]
    upd = "UPDATE olap.fact_quality_inspection SET dq_flag_code = 'OUTLIER' WHERE quality_inspection_sk = (SELECT min(quality_inspection_sk) FROM olap.fact_quality_inspection)"
    assert 'needs a reason' in ask(db, q, 'production_shipping', upd, strong=True, ok=False)[2]
    ask(db, q, 'production_shipping', upd, strong=True, reason='scale fault')
    assert db.run("SELECT field_name, new_value, changed_by, reason FROM meta.audit_log WHERE table_name = 'fact_quality_inspection'") == f'dq_flag_code|OUTLIER|{q}|scale fault'


def test_consignment_owner_reads_holder_writes(db):
    k = lambda p: db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{p}'")
    kr, gj, lc = k('ENT-KR'), k('ENT-APC-GJ'), k(db.party['logistics'])
    hub, lead, sales = (db.who[x][0] for x in ('hub_manager', 'logistics_lead', 'sales_manager'))
    held = db.run(f'SELECT count(*) FROM olap.fact_inventory WHERE owner_party_key = {gj} AND holder_party_key = {lc}')
    q = f'SELECT count(*) FROM olap.fact_inventory WHERE holder_party_key = {lc}'
    assert held != '0' and ask(db, hub, 'production_shipping', q) == held                                          # the owner sees its own stock at the logistics center
    assert ask(db, lead, 'logistics_center', q) == db.run(q)                                                        # the holder sees all it holds, goods moved in from other hubs too
    put = lambda i, o, h: f'INSERT INTO olap.fact_inventory (inventory_sk, date_key, owner_party_key, holder_party_key) VALUES ({i}, 20270101, {o}, {h})'
    ask(db, lead, 'logistics_center', put(970000001, gj, lc))                                                       # Korea writes what it holds
    assert 'row-level security' in ask(db, hub, 'production_shipping', put(970000002, gj, lc), ok=False)[2]         # the owner does not
    ask(db, hub, 'production_shipping', put(970000003, gj, 'NULL'))                                                 # before handover it does
    upd = lambda what: f'UPDATE olap.fact_inventory SET {what} WHERE inventory_sk = 970000001'
    assert 'whose record' in ask(db, lead, 'logistics_center', upd(f'owner_party_key = {kr}'), strong=True, reason='x', ok=False)[2]     # Korea cannot turn held stock into its own
    ask(db, lead, 'logistics_center', upd('quantity_boxes = 5'), strong=True, reason='recount')
    assert db.run('SELECT quantity_boxes::int FROM olap.fact_inventory WHERE inventory_sk = 970000001') == '5'
    db.run('DELETE FROM olap.fact_inventory WHERE inventory_sk IN (970000001, 970000003)')
    # Korea sells it; the farming corporation sees what is asked of it, not orders, customers, sales or deliveries, and neither does its AI
    sold = f'SELECT count(*) FROM olap.fact_sales WHERE owner_party_key = {gj}'
    assert ask(db, sales, 'order_payment', sold) == db.run(sold) != '0'
    for who in (hub, 'J-AI-GJ'):
        for t in ('fact_sales', 'fact_order', 'fact_logistics', 'dim_customer', 'dim_price', 'fact_pos_sales', 'fact_kitchen_batch'):
            assert ask(db, who, 'ai', f'SELECT count(*) FROM olap.{t}') == '0', (who, t)
        for t in ('fact_production_request', 'fact_quality_claim'):
            assert ask(db, who, 'ai', f'SELECT count(*) FROM olap.{t}') == db.run(f'SELECT count(*) FROM olap.{t} WHERE counter_party_key = {gj}') != '0'
        assert ask(db, who, 'ai', "SELECT count(*) FROM olap.fact_ai_decision JOIN olap.dim_decision_type USING (decision_type_key) WHERE decision_type_code = 'ALLOC'") == '0'
    # Korea's AI and sales staff see orders and the volume made, not how it was grown
    for who in ('J-AI', sales):
        assert ask(db, who, 'ai', 'SELECT count(*) FROM olap.fact_production_supply') != '0' != ask(db, who, 'ai', 'SELECT count(*) FROM olap.fact_order')
        for t in ('fact_harvest', 'fact_environment', 'fact_growth_observation'):
            assert ask(db, who, 'ai', f'SELECT count(*) FROM olap.{t}') == '0', (who, t)


def test_extracts_follow_the_rights_of_the_caller(db):
    if db.run("SELECT to_regnamespace('serve') IS NULL") == 't':
        pytest.skip('this tree has no extracts yet')
    views = db.run("SELECT relname FROM pg_class WHERE relnamespace = 'serve'::regnamespace AND relkind = 'v'").split('\n')
    funcs = {'trace_box': "serve.trace_box('NO-SUCH-BOX')", 'boxes_of_shaft': 'serve.boxes_of_shaft(1, 20270101, 20270102)'}
    assert set(views) | set(funcs) == set(POL['extracts'])                                        # every extract has its servers
    who = {'production_shipping': 'hub_manager', 'logistics_center': 'logistics_lead', 'delivery': 'logistics_lead', 'order_payment': 'sales_manager', 'finance_korea': 'finance_team',
           'finance_apc': 'country_executive', 'processing': 'kitchen_lead', 'ai': 'country_executive', 'ai_external': 'direct_customer'}
    for name in views + list(funcs):
        for server, role in who.items():
            r = ask(db, db.who[role][0], server, f'SELECT count(*) FROM {funcs.get(name, "serve." + name)}', ok=False)
            assert (r[0] == 0) == (server in POL['extracts'][name]), (name, server, r[2])
    gj = db.run("SELECT party_key FROM olap.dim_party WHERE party_id = 'ENT-APC-GJ'")
    hub, cust = db.who['hub_manager'][0], db.who['direct_customer'][0]
    req = 'SELECT count(*) FROM serve.production_request'
    assert ask(db, hub, 'production_shipping', req) == db.run(f'{req} WHERE counter_party_key = {gj}') != '0'
    me = db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{db.party['CUSTOMER']}'")
    for server in ('order_payment', 'ai_external'):
        assert ask(db, cust, server, 'SELECT string_agg(DISTINCT counter_party_key::text, \',\') FROM serve.customer_order') == me
        assert 'permission denied' in ask(db, cust, server, 'SELECT quantity_packed FROM olap.dim_product_lot', ok=False)[2]
    assert ask(db, hub, 'ai', 'SELECT (SELECT count(*) FROM serve.sales_day) + (SELECT count(*) FROM serve.delivery) + (SELECT count(*) FROM serve.store_day)') == '0'


def test_box_scans_close_to_the_farm_after_handover(db):
    if db.run("SELECT to_regclass('olap.fact_box_scan') IS NULL") == 't':
        pytest.skip('this tree has no box scans yet')
    k = lambda p: db.run(f"SELECT party_key FROM olap.dim_party WHERE party_id = '{p}'")
    gj, lc = k('ENT-APC-GJ'), k(db.party['logistics'])
    hub, lead = db.who['hub_manager'][0], db.who['logistics_lead'][0]
    put = lambda i, h: f"INSERT INTO olap.fact_box_scan (box_scan_sk, date_key, scan_id, box_id, owner_party_key, holder_party_key) VALUES ({i}, 20270101, 'T{i}', 'T-BOX', {gj}, {h})"
    ask(db, hub, 'production_shipping', put(960000001, 'NULL'))
    ask(db, lead, 'logistics_center', put(960000002, lc))
    assert 'row-level security' in ask(db, hub, 'production_shipping', put(960000003, lc), ok=False)[2]
    q = "SELECT string_agg(box_scan_sk::text, ',') FROM olap.fact_box_scan WHERE box_id = 'T-BOX'"
    assert ask(db, hub, 'production_shipping', q) == '960000001' and ask(db, lead, 'logistics_center', q) == '960000002'
    db.run("DELETE FROM olap.fact_box_scan WHERE box_id = 'T-BOX'")


def test_giving_rights(db):
    srv = login('permission')
    exe, hub, ceo = (db.who[x][0] for x in ('country_executive', 'hub_manager', 'farming_corporation_executive'))
    hr = db.who['hr_officer'][0]
    db.run("INSERT INTO iam.principal (principal_id, kind, directory_id) VALUES ('P-NEW', 'PERSON', 'test-new')", srv)
    give = lambda pid, role, party, by, ok: db.run(f"INSERT INTO iam.assignment (principal_id, role_code, party_key, requested_by, approved_by, reason) SELECT '{pid}', '{role}', party_key, '{by}', '{ok}', 'test' FROM iam.test_party WHERE party_id = '{party}'", srv, ok=False)
    db.run('CREATE TABLE iam.test_party AS SELECT party_id, party_key FROM olap.dim_party; GRANT SELECT ON iam.test_party TO srv_permission')   # so that the test can name parties by code
    no = lambda r, text: r[0] != 0 and text in r[2]
    assert no(give('P-NEW', 'production_staff', 'ENT-APC-GJ', hr, hr), 'two people')
    assert no(give(hub, 'production_staff', 'ENT-APC-GJ', hr, hub), 'to themselves')
    assert no(give('P-NEW', 'production_staff', 'ENT-APC-PJ', hr, hub), 'approver does not hold')           # the Gongju manager cannot give rights at Paju
    assert no(give('P-NEW', 'hub_manager', 'ENT-APC-GJ', hr, hub), 'approver does not hold')
    assert no(give('P-NEW', 'hub_manager', 'ENT-KR', hr, exe), 'cannot be given')
    assert no(give('P-NEW', 'hub_manager', 'ENT-APC-GJ', hr, exe), 'approver does not hold')              # a farming corporation appoints its own manager
    assert no(give('P-NEW', 'finance_team', 'ENT-APC-GJ', hr, exe), 'approver does not hold')
    assert ceo and no(give(db.who['finance_team'][0], 'country_executive', 'ENT-KR', hr, exe), 'Roles conflict')
    assert no(give(db.who['auditor'][0], 'sales_manager', 'ENT-KR', hr, exe), 'Roles conflict')
    assert give('P-NEW', 'production_staff', 'ENT-APC-GJ', hr, hub)[0] == 0
    t = token(db, 'P-NEW', 'production_shipping')
    assert int(ask(db, '', 'production_shipping', 'SELECT count(*) FROM olap.fact_harvest', tok=t)) > 0
    db.run("UPDATE iam.assignment SET valid_to = now(), reason = 'moved' WHERE principal_id = 'P-NEW'", srv)
    assert ask(db, '', 'production_shipping', 'SELECT count(*) FROM olap.fact_harvest', tok=t) == '0'        # ends at once
    assert 'only be ended' in db.run("UPDATE iam.assignment SET valid_to = 'infinity' WHERE principal_id = 'P-NEW'", srv, ok=False)[2]
    assert db.run("SELECT string_agg(action, ',' ORDER BY history_id) FROM iam.assignment_history WHERE new_row ->> 'principal_id' = 'P-NEW'") == 'INSERT,UPDATE'
    assert int(db.run("SELECT count(*) FROM iam.access_log WHERE event = 'DENIED'")) > 0
