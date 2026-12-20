"""Generate the national warehouse DDL (PostgreSQL 16 / Aurora PostgreSQL) from the OLAP field dictionary.

Usage:
    python design/sql/tools/generate_ddl.py design/dictionary/Saessak_OLAP_Field_Dictionary_20261220.xlsx design/sql

Writes 010_dimensions.sql, 020_facts.sql, 030_support.sql, 040_foreign_keys.sql
and global/010_global_lake_tables.sql.
The dictionary is the single source of truth: change a field there, then re-run this script.
Hand-written files (000, 050, 070, global/020) are not touched.
"""
import re
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

import openpyxl

# Facts with high row counts are range-partitioned by date_key (one partition per month).
PARTITIONED_FACTS = {"FACT-004", "FACT-005"}

HEADER = """-- GENERATED FILE. Do not edit by hand.
-- Source: {src}
-- Generator: design/sql/tools/generate_ddl.py
-- Target: PostgreSQL 16 (Amazon Aurora PostgreSQL-Compatible, Serverless v2)
"""


def pg_type(t):
    t = (t or "").strip().upper()
    if t == "TIMESTAMP":
        return "TIMESTAMPTZ"
    if t == "JSON":
        return "JSONB"
    if t.startswith("DECIMAL"):
        return t.replace("DECIMAL", "NUMERIC")
    return t


def sql_str(s):
    return "'" + str(s).replace("'", "''") + "'"


def load(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    tables = OrderedDict()  # table_id -> dict(name, kind, grain, fields=[...])

    def add(kind, row, role_idx, ref_idx, desc_idx, unit_idx):
        tid, tname = row[0], row[1]
        if not tid:
            return
        t = tables.setdefault(
            tid, dict(name=tname, kind=kind, grain=row[7], fields=[])
        )
        t["fields"].append(
            dict(
                name=row[3],
                type=pg_type(row[4]),
                unit=row[unit_idx],
                ref=row[ref_idx] if ref_idx is not None else None,
                role=row[role_idx],
                desc=row[desc_idx],
            )
        )

    for r in list(wb["Dimension Dictionary"].iter_rows(values_only=True))[1:]:
        add("dim", r, 10, 6, 9, 5)
    for r in list(wb["Fact Dictionary"].iter_rows(values_only=True))[1:]:
        add("fact", r, 10, 6, 9, 5)
    for r in list(wb["Support Structures"].iter_rows(values_only=True))[1:]:
        add("sup", r, 6, None, 8, 5)

    grains = {}
    for r in list(wb["Index"].iter_rows(values_only=True))[1:]:
        if r[0]:
            grains[r[0]] = r[3]
    for tid, t in tables.items():
        t["grain"] = grains.get(tid, t["grain"])

    # Support-structure FK targets are not in the sheet; they are fixed here.
    sup_refs = {("SUP-006", "scenario_id"): "SUP-005"}
    for tid, t in tables.items():
        if t["kind"] == "sup":
            for f in t["fields"]:
                f["ref"] = sup_refs.get((tid, f["name"]))
    return tables


def tname(t):
    schema = {"dim": "olap", "fact": "olap", "sup": "meta"}[t["kind"]]
    return f"{schema}.{t['name'].lower()}"


def pk_of(t):
    pks = [f["name"] for f in t["fields"] if f["role"] == "PK"]
    if pks:
        return pks
    # Support tables without a surrogate key use their natural key.
    return [f["name"] for f in t["fields"] if f["role"] == "NK"][:1]


def is_scd(t):
    return any(f["name"] == "valid_from" for f in t["fields"])


def build(tables, src, out):
    out = Path(out)
    files = {"dim": [], "fact": [], "sup": []}
    comments = {"dim": [], "fact": [], "sup": []}
    fks = []
    unique_targets = set()  # (table_id, column) that must be unique for an FK

    def resolve_fk(tid, f):
        ref = f["ref"]
        if not ref or ref == "-" or ref not in tables or ref == tid:
            return None
        target = tables[ref]
        tpk = pk_of(target)
        tcols = {c["name"]: c for c in target["fields"]}
        if len(tpk) == 1 and f["type"] == tcols[tpk[0]]["type"]:
            col = tpk[0]
        elif f["name"] in tcols and f["type"] == tcols[f["name"]]["type"]:
            col = f["name"]
            unique_targets.add((ref, col))
        else:
            return None
        if ref in PARTITIONED_FACTS:
            return None  # FKs into partitioned facts would need the partition key too
        return ref, col

    for tid, t in tables.items():
        name = tname(t)
        lines = []
        for f in t["fields"]:
            nn = " NOT NULL" if f["role"] in ("PK", "NK") else ""
            lines.append(f"    {f['name']} {f['type']}{nn}")
            if f["role"] == "FK":
                r = resolve_fk(tid, f)
                if r:
                    fks.append((tid, f["name"], r[0], r[1]))
        pk = pk_of(t)
        partitioned = tid in PARTITIONED_FACTS
        if partitioned and "date_key" not in pk:
            pk = pk + ["date_key"]
        if pk:
            lines.append(f"    CONSTRAINT pk_{t['name'].lower()} PRIMARY KEY ({', '.join(pk)})")
        ddl = f"-- {tid} {t['name']}: {t['grain']}\nCREATE TABLE IF NOT EXISTS {name} (\n" + ",\n".join(lines) + "\n)"
        if partitioned:
            ddl += " PARTITION BY RANGE (date_key)"
        ddl += ";\n"
        files[t["kind"]].append(ddl)

        table_comment = f"{tid}. Grain: {t['grain']}"
        c = [f"COMMENT ON TABLE {name} IS {sql_str(table_comment)};"]
        for f in t["fields"]:
            d = f["desc"] or ""
            if f["unit"]:
                d += f" [unit: {f['unit']}]"
            if d:
                c.append(f"COMMENT ON COLUMN {name}.{f['name']} IS {sql_str(d)};")
        comments[t["kind"]].append("\n".join(c) + "\n")

    # Natural-key unique indexes. SCD type 2 dimensions keep history, so the key is (natural key, valid_from).
    idx = []
    for tid, t in tables.items():
        nks = [f["name"] for f in t["fields"] if f["role"] == "NK"]
        if t["kind"] == "dim" and nks:
            cols = nks + (["valid_from"] if is_scd(t) else [])
            idx.append(
                f"CREATE UNIQUE INDEX IF NOT EXISTS ux_{t['name'].lower()}_nk ON {tname(t)} ({', '.join(cols)});"
            )
            if is_scd(t) and any(f["name"] == "is_current" for f in t["fields"]):
                idx.append(
                    f"CREATE UNIQUE INDEX IF NOT EXISTS ux_{t['name'].lower()}_current ON {tname(t)} ({', '.join(nks)}) WHERE is_current;"
                )
    for ref, col in sorted(unique_targets):
        t = tables[ref]
        if pk_of(t) == [col]:
            continue
        idx.append(
            f"CREATE UNIQUE INDEX IF NOT EXISTS ux_{t['name'].lower()}_{col} ON {tname(t)} ({col});"
        )

    # Fact access paths: date, hub and LOT are the common filters.
    for tid, t in tables.items():
        if t["kind"] != "fact":
            continue
        names = [f["name"] for f in t["fields"]]
        for col in ("date_key", "location_key", "module_key", "lot_key"):
            if col in names:
                idx.append(
                    f"CREATE INDEX IF NOT EXISTS ix_{t['name'].lower()}_{col} ON {tname(t)} ({col});"
                )

    part = []
    for tid in sorted(PARTITIONED_FACTS):
        t = tables[tid]
        n = tname(t)
        part.append(
            f"-- Monthly partitions for {n}. Create next month's partition ahead of time (pg_partman or a scheduled job).\n"
            f"CREATE TABLE IF NOT EXISTS {n}_2027_01 PARTITION OF {n} FOR VALUES FROM (20270101) TO (20270201);\n"
            f"CREATE TABLE IF NOT EXISTS {n}_default PARTITION OF {n} DEFAULT;\n"
        )

    head = HEADER.format(src=Path(src).name)
    (out / "010_dimensions.sql").write_text(
        head + "\n" + "\n".join(files["dim"]) + "\n" + "\n".join(comments["dim"]), encoding="utf-8"
    )
    (out / "020_facts.sql").write_text(
        head + "\n" + "\n".join(files["fact"]) + "\n" + "\n".join(part) + "\n" + "\n".join(comments["fact"]),
        encoding="utf-8",
    )
    (out / "030_support.sql").write_text(
        head + "\n" + "\n".join(files["sup"]) + "\n" + "\n".join(comments["sup"]), encoding="utf-8"
    )
    fk_lines = []
    for tid, col, ref, rcol in fks:
        a, b = tables[tid], tables[ref]
        cname = f"fk_{a['name'].lower()}_{col}"[:63]
        # PostgreSQL cannot add NOT VALID foreign keys on partitioned tables; those are validated at creation.
        nv = "" if tid in PARTITIONED_FACTS else " NOT VALID"
        fk_lines.append(
            f"ALTER TABLE {tname(a)} ADD CONSTRAINT {cname} FOREIGN KEY ({col}) REFERENCES {tname(b)} ({rcol}){nv};"
        )
    (out / "040_foreign_keys.sql").write_text(
        head
        + "\n-- Natural-key, unique and access-path indexes\n"
        + "\n".join(idx)
        + "\n\n-- Foreign keys. NOT VALID: enforced for new rows, existing rows are checked with VALIDATE CONSTRAINT after bulk loads.\n"
        + "\n".join(fk_lines)
        + "\n",
        encoding="utf-8",
    )
    counts = defaultdict(int)
    for t in tables.values():
        counts[t["kind"]] += 1
    print(
        f"dimensions={counts['dim']} facts={counts['fact']} support={counts['sup']} "
        f"fields={sum(len(t['fields']) for t in tables.values())} fks={len(fks)} indexes={len(idx)}"
    )


def athena_type(t):
    t = t.upper()
    if t.startswith("VARCHAR") or t.startswith("CHAR") or t == "JSONB":
        return "string"
    if t.startswith("NUMERIC"):
        return t.replace("NUMERIC", "decimal")
    return {"BIGINT": "bigint", "INTEGER": "int", "BOOLEAN": "boolean", "DATE": "date",
            "TIMESTAMPTZ": "timestamp"}.get(t, "string")


def build_global(tables, src, out):
    """Athena (Apache Iceberg) tables in the global data lake owned by Saessak Holdings (UK).

    Every country replica keeps the national columns unchanged and adds country_code and
    source_account_id, so one query can read all countries side by side.
    """
    gdir = Path(out) / "global"
    gdir.mkdir(exist_ok=True)
    parts = [HEADER.format(src=Path(src).name).replace(
        "-- Target: PostgreSQL 16 (Amazon Aurora PostgreSQL-Compatible, Serverless v2)",
        "-- Target: Amazon Athena engine v3, Apache Iceberg tables in the global data lake (UK account)")]
    parts.append("CREATE DATABASE IF NOT EXISTS saessak_global;\n")
    for tid, t in tables.items():
        cols = [f"    {f['name']} {athena_type(f['type'])}" for f in t["fields"]]
        cols += ["    country_code string", "    source_account_id string", "    replicated_at timestamp"]
        names = [f["name"] for f in t["fields"]]
        part = "country_code"
        if t["kind"] == "fact" and "date_key" in names:
            part += ", truncate(100, date_key)"  # one partition per country and month (YYYYMM)
        parts.append(
            f"-- {tid} {t['name']}\n"
            f"CREATE TABLE IF NOT EXISTS saessak_global.{t['name'].lower()} (\n" + ",\n".join(cols) + "\n)\n"
            f"PARTITIONED BY ({part})\n"
            f"LOCATION 's3://saessak-global-lake-<GLOBAL_ACCOUNT_ID>/curated/{t['name'].lower()}/'\n"
            "TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');\n"
        )
    (gdir / "010_global_lake_tables.sql").write_text("\n".join(parts), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tables = load(sys.argv[1])
    build(tables, sys.argv[1], sys.argv[2])
    build_global(tables, sys.argv[1], sys.argv[2])
