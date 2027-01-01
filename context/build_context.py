"""Build the public, read-only context files from the field dictionary, the master data and the model results.

    python context/build_context.py

Nothing here is written by hand: change the dictionary, the master data or the models, then run this again.
Customer, employee and supplier rows are never exported, only the description of those tables.
"""
import csv
import glob
import json
import os
import re
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ai'))
from saessak_ai.explain import DECISION, LOOP, PREDICTION, RELEASE_RULE, REVALIDATE, SIMPLE  # noqa: E402
from saessak_ai.registry import DECISIONS, NAMES, PREDICTIONS, VERSION  # noqa: E402

OUT = os.path.join(ROOT, 'context')
SITE = 'https://saessakholdings.com/context/'
AUDIT = {'valid_from', 'valid_to', 'is_current', 'data_class', 'simulation_run_id', 'source_system', 'loaded_at'}
NOTICE = ('All numbers are SYNTHETIC: produced by the Saessak simulator from planning values and placeholders, not measured on a farm. '
          'They show how the data is structured and that the models run. They do not show real yields or real accuracy.')


def master(dim, drop=()):
    f = glob.glob(os.path.join(ROOT, 'simulator', 'master', f'{dim}_*.csv'))[0]
    return [{k: v for k, v in r.items() if k not in AUDIT and k not in drop} for r in csv.DictReader(open(f, encoding='utf-8'))]


def num(v):
    try:
        x = float(v)
        return int(x) if x == int(x) else x
    except (TypeError, ValueError):
        return v or None


def save(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump({'notice': NOTICE, 'site': SITE, **obj}, f, ensure_ascii=False, indent=1)
    print(name, os.path.getsize(os.path.join(OUT, name)))


def dictionary():
    wb = openpyxl.load_workbook(os.path.join(ROOT, 'design', 'dictionary', 'Saessak_OLAP_Field_Dictionary_20261220.xlsx'), read_only=True)
    T = {}
    for sheet, kind in (('Dimension Dictionary', 'dimension'), ('Fact Dictionary', 'fact'), ('Support Structures', 'support')):
        it = wb[sheet].iter_rows(values_only=True); h = next(it)
        for r in it:
            r = dict(zip(h, r))
            if not r['Table ID']:
                continue
            t = T.setdefault(r['Table ID'], dict(id=r['Table ID'], name=r['Table Name'], kind=kind, one_row_is=r['Grain'], collected=r.get('Collection Frequency'), fields=[]))
            f = dict(id=r['Field ID'], name=r['Field Name'], type=r['Data Type'], unit=r['Unit'], meaning=r['Description'], key=r['Key Role'], value_class=r.get('Value Class'), ai_role=r.get('AI Role'))
            ref = re.findall(r'(?:DIM|FACT|SUP)-\d{3}', str(r.get('Dimension') or ''))
            if 'FK' in str(r['Key Role']) and ref:
                f['refers_to'] = ref
            t['fields'].append({k: v for k, v in f.items() if v not in (None, '', '-')})
    rules = [r[0] for r in wb['README'].iter_rows(values_only=True) if r[0]]
    rules = [x for x in rules if re.match(r'\d\. |Value Class', x)]
    causal = [dict(id=r[0], topic=r[1], fields=r[2], rule=r[4]) for r in list(wb['Causal Model'].iter_rows(values_only=True))[1:] if r[0]]
    return T, rules, causal


def doc13(P, D):
    """Technical document 13, written from the same data as ai_models.json."""
    name = {d['decision']: d['name'] for d in D}
    pc = lambda v: f'{100 * v:.1f}%'
    def res(p):
        h = p.get('holdout')
        if not h:
            return 'nothing to learn from: ' + p['reason'].split(';')[0], '–'
        if p['metric'] == 'AUC':
            return f"AUC {h['auc_model']:.2f}", f"AUC {h['auc_simple_rule']:.2f}"
        return (pc(h['wape_model']) if p['status'] == 'TRAINED' else 'not better'), pc(h['wape_simple_rule'])
    use = dict(TRAINED='Trained model', SIMPLE_RULE='Simple rule', NOT_TRAINABLE='Not used')
    o = ['# 13. AI models and decision rules', '', '**Status:** describes the v0.2 models on synthetic data, version 0.3, last updated 2027-01-01 (first version 2026-12-30). No hub is in operation yet.', '', '> Written by `python context/build_context.py` from `ai/saessak_ai/explain.py` and `ai/models/metrics.json`. Do not edit by hand.', '',
         'What the 11 predictions read and give, what the 13 decisions aim at and refuse, and what happens with the result. All figures come from SYNTHETIC data and say nothing about accuracy on a real farm.', '',
         '## 1. Predictions', '', RELEASE_RULE, '', 'WAPE is total error as a share of the total; lower is better. AUC measures ranking: 0.5 is chance, 1.0 is perfect. Trained models use gradient boosting.', '',
         '| Prediction | Reads | Gives | Ahead | Model error | Simple rule error | In use | Serves |', '|---|---|---|---|---|---|---|---|']
    for p in P:
        a, b = res(p)
        o.append(f"| {p['name']} (`{p['prediction']}`) | {p['reads']} | {p['gives']} | {p['ahead']} | {a} | {b} | {use[p['status']] + (': ' + SIMPLE[p['prediction']].lower() if p['prediction'] in SIMPLE else '')} | {', '.join(name[c] for c in p['used_by']) or 'No decision yet; shown to people'} |")
    o += ['', f'The separate simulation also decides the release, so its scores are slightly favourable. A model for contamination also needs at least 30 results above the limit to learn from; there are {json.load(open(os.path.join(ROOT, "ai", "models", "metrics.json")))["CONTAM"]["train_events"]}.', '',
          '## 2. Decisions', '', 'The 13 decisions are planning rules that use the predictions. None is a trained model, and none solves a mathematical optimisation: there is an aim and a rule, not an objective function that is minimised. Their effect on lost sales, waste and cost has not been measured yet.', '',
          'The rules already stay inside the limits. The safety check (`ai/saessak_ai/safety.py`) runs again on every proposal, so a wrong rule or a plan changed by a person is stopped as well. It reads capacity, stock and setpoint limits from the database, never from the proposal, and adds up everything that shares one module or one stock. A new proposal is stored as Pending, a stopped one as Rejected with the reason. While the models are in development a person decides on every proposal, also on the types that DIM-504 lets run without approval after release.', '',
          '| Decision | Aim | Rule | Stopped when | Not in the code yet |', '|---|---|---|---|---|']
    o += [f"| {d['name']} (`{d['decision']}`) | {d['aim']} | {d['rule']} | {d['stopped_when']} | {d['not_in_the_code_yet']} |" for d in D]
    o += ['', '### Example: one sowing decision', '', 'Green pea at the simulated Gongju hub, planned on the evening of 1 October 2027 for harvest on 11 October:', '',
          '1. Expected orders on harvest day: 635 kg.', '2. Safety margin: plus 210 kg. Half of the 266 kg expected to be left in stock: minus 133 kg. Needed: 712 kg.', '3. Expected yield 1.301 kg per crate, so 547 crates.',
          '4. All seven microgreens together need more than the 3,200 crates the module takes in a day, so each is cut to 82%: 448 crates, a whole number of 8-crate bundles.', '5. The safety check passes. The proposal waits for a person.', '',
          'The same day can be replayed at https://saessakholdings.com/experience/.', '',
          '## 3. After approval', '', '| Step | Status | Content |', '|---|---|---|']
    o += [f"| {b} | {'Built' if a == 'BUILT' else 'Designed, not built'} | {c} |" for a, b, c in LOOP]
    o += ['', 'Fields that carry the loop: FACT-018 `based_on_prediction_id`, `approval_status`, `approved_by_key`, `execution_ref`; FACT-005 `decision_id`, `execution_status`, `executed_value`; FACT-017 `predicted_value`, never written into a measured field. See [06](06-process-flows.md) and [12](12-physical-ai-execution.md).', '',
          '## 4. Testing again with real data (plan)', '', 'None of this has happened yet, because no farm is operating. The pilot supplies equipment records; yield, quality and demand need operating data from the first hub in Gongju.', '']
    o += [f'{i}. **{a}.** {b}' for i, (a, b) in enumerate(REVALIDATE, 1)]
    with open(os.path.join(ROOT, 'docs', 'architecture', '13-ai-models.md'), 'w') as f:
        f.write('\n'.join(o) + '\n')


def main():
    T, rules, causal = dictionary()
    n = {k: sum(t['kind'] == k for t in T.values()) for k in ('dimension', 'fact', 'support')}
    save('dictionary.json', dict(title='Saessak OLAP field dictionary', counts={**n, 'fields': sum(len(t['fields']) for t in T.values())}, reading_rules=rules, cause_and_effect=causal, tables=list(T.values())))

    # growing standards: variety, cycle, recipe setpoints with the range a controller may use
    stage = {r['growth_stage_key']: r for r in master('DIM-009')}; par = {r['environmental_parameter_key']: r for r in master('DIM-201')}
    crop = {r['crop_key']: r['crop_name'] for r in master('DIM-006')}; prof = {r['crop_operating_profile_key']: r for r in master('DIM-110')}
    rule = {r['operating_profile_key']: r for r in master('DIM-116')}
    recipes = {}
    for r in master('DIM-102'):
        recipes.setdefault(r['variety_key'], []).append(r)
    sp = {}
    for r in master('DIM-202'):
        sp.setdefault(r['recipe_key'], []).append(dict(stage=stage[r['growth_stage_key']]['stage_code'], parameter=par[r['parameter_key']]['parameter_code'], unit=par[r['parameter_key']]['standard_unit'],
                                                      target=num(r['target_value']), lower=num(r['lower_limit']), upper=num(r['upper_limit'])))
    V = []
    for v in master('DIM-007'):
        p = prof[v['operating_profile_key']]; o = rule[v['operating_profile_key']]
        V.append(dict(variety_id=v['variety_id'], variety=v['variety_name'], crop=crop[v['crop_key']], profile=p['operating_profile_name'], module_class=p['module_class'], cycle_days=num(v['standard_cycle_days']),
                      dark_days=num(v['standard_dark_days']), seed_g_per_crate=num(v['seed_rate_g_per_crate']), tiers_per_harvest=num(o['crates_per_harvest_unit']), rule_basis=o['rule_basis'],
                      recipes=[dict(recipe_id=r['recipe_id'], version=r['recipe_version'], irrigation=r['irrigation_pattern'], setpoints=sp.get(r['production_recipe_key'], [])) for r in recipes.get(v['variety_key'], [])]))
        if not V[-1]['recipes']:
            V[-1]['note'] = 'Named only. The cycle is the SS plan, not a tested cycle; no seed rate, recipe or product yet, and the simulator does not grow it.'
    save('growing_standards.json', dict(title='Varieties, cycles and recipe setpoints', status='Planning values. Setpoints and seed rates are placeholders until measured.', varieties=V))

    # AI: what is predicted, what is decided, how well it did
    M = json.load(open(os.path.join(ROOT, 'ai', 'models', 'metrics.json')))
    pt = {r['prediction_type_code']: r for r in master('DIM-502')}
    P = []
    for c, p in PREDICTIONS.items():
        m = M[c]
        x = dict(prediction=c, name=pt[c]['prediction_type_name'], area=pt[c]['domain_area'], target_field=pt[c]['target_field_id'], one_prediction_per=p['grain'], unit=p['unit'], reads=PREDICTION[c]['input'], gives=PREDICTION[c]['output'], ahead=PREDICTION[c]['ahead'], used_by=PREDICTION[c]['used_by'], **({'simple_rule': SIMPLE[c]} if c in SIMPLE else {}), model_id=m['model_id'], status=m['status'])
        for k in ('champion', 'metric', 'features', 'horizons', 'note', 'reason', 'file'):
            if k in m:
                x[k] = m[k]
        for k in ('test', 'holdout'):
            if m.get(k):
                x[k] = {a: (round(b, 4) if isinstance(b, float) else b) for a, b in m[k].items() if a != 'by_horizon'}
        P.append(x)
    D = [dict(decision=r['decision_type_code'], name=r['decision_type_name'], area=r['domain_area'], planner=f"{DECISIONS[r['decision_type_code']]}-{VERSION}", carried_out_by=r['executor_layer'],
              person_must_approve=True, person_must_approve_after_release=r['requires_human_approval'] == 'True', kind='rule', aim=DECISION[r['decision_type_code']]['aim'], rule=DECISION[r['decision_type_code']]['rule'], stopped_when=DECISION[r['decision_type_code']]['refuses'],
              not_in_the_code_yet=DECISION[r['decision_type_code']]['not_yet'], safety_boundary=r['safety_boundary']) for r in master('DIM-504')]
    save('ai_models.json', dict(title='Saessak AI models', version=VERSION, trained_on=M['_data'], status_meaning=dict(
        TRAINED='The trained model beat the simple rule on data it had not seen and is used.', SIMPLE_RULE='A trained model did not beat a simple rule, so the simple rule is used.',
        NOT_TRAINABLE='The data holds nothing to learn from yet.'), metric_meaning=dict(WAPE='Total absolute error as a share of the total. Lower is better.', AUC='How well cases are ranked. 0.5 is chance, 1.0 is perfect.'),
        release_rule=RELEASE_RULE, after_approval=[dict(status=a, step=b, detail=c) for a, b, c in LOOP], revalidation_plan=[dict(step=a, detail=b) for a, b in REVALIDATE],
        predictions=P, decisions=D, limits='The models read and propose. They send no command to any machine. While in development every decision waits for a person.'))

    doc13(P, D)
    hubs = [dict(hub_id=r['hub_id'], name=r['hub_name'], province=r['province'], status=r['hub_status']) for r in master('DIM-002')]
    save('index.json', dict(title='Saessak Holdings public context', version='1.0', access='Read only. Files are served over HTTPS; there is no way to write or to reach a machine.',
        boundary=dict(open='Data and knowledge: these files and the read-only MCP server. No account needed.',
                      sign_in='Running simulations on a Saessak server or changing data. Not offered yet; it will need a sign-in and have call limits.',
                      closed='Equipment control. It sits on a separate network that no public file, API or MCP server can reach. Emergency stop and safety interlocks work at the hub without MCP or the cloud.',
                      document='https://github.com/joa337/saessak-holdings/blob/main/docs/architecture/15-mcp-and-control-boundary.md'),
        about='Saessak Holdings plans gravity-descent vertical farms: crates enter at the top of a shaft, descend tier by tier as the lowest tiers are harvested, and the same data model links growing, processing, stores and sales.',
        files=[dict(file='dictionary.json', use='What every table and field means, its unit and whether it is measured, planned, predicted or decided'),
               dict(file='growing_standards.json', use='Varieties, growing cycles and recipe setpoints with allowed ranges'),
               dict(file='ai_models.json', use='What the AI predicts and decides, test results, safety boundaries')],
        planned_hubs=hubs, documents='https://github.com/joa337/saessak-holdings/tree/main/docs/architecture', source='https://github.com/joa337/saessak-holdings', mcp='https://github.com/joa337/saessak-holdings/tree/main/context'))
    with open(os.path.join(ROOT, 'llms.txt'), 'w') as f:
        f.write(f"""# Saessak Holdings

> Gravity-descent vertical farms planned across Korea, with one data model from sowing to sales. Being incorporated; nothing is in operation yet.

{NOTICE}

## Context files (JSON, read only)

- [Index]({SITE}index.json): what is here and how to read it
- [Field dictionary]({SITE}dictionary.json): {n['dimension']} dimensions, {n['fact']} facts, meaning, unit and value class of every field
- [Growing standards]({SITE}growing_standards.json): varieties, cycles and recipe setpoints with allowed ranges
- [AI models]({SITE}ai_models.json): {len(P)} prediction types, {len(D)} decision types, test results, the rule behind each decision and when it is stopped

## What is open and what is closed

Data and knowledge are open to anyone. Equipment control is closed: nothing published here can run, change or stop anything on a farm.

## Documents

- [MCP and control boundary](https://github.com/joa337/saessak-holdings/blob/main/docs/architecture/15-mcp-and-control-boundary.md)
- [AI Experience: plan one simulated day in the browser](https://saessakholdings.com/experience/)
- [Architecture](https://github.com/joa337/saessak-holdings/tree/main/docs/architecture)
- [AI models: code and model files](https://github.com/joa337/saessak-holdings/tree/main/ai)
- [MCP server: lets an AI assistant query these files](https://github.com/joa337/saessak-holdings/tree/main/context)
""")


if __name__ == '__main__':
    main()
