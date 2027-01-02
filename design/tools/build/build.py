import json
P=json.load(open('/tmp/md/parts.json'))
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Saessak OLAP dimension map</title>
<meta name="claude:search" content="A one-page map of the Saessak Holdings OLAP data model: {P["ndims"]} dimension tables in seven groups, the {P["nfacts"]} fact tables they describe, and the physical and crop hierarchies. Line diagrams with a fact-by-group matrix, like a star-schema poster.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Spectral:wght@500&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0d0e18);--ink:light-dark(#14110f,#e8e8ef);--mut:light-dark(#5b5f6b,#a3a7b6);--ac:light-dark(#1d2bd8,#8f99ff);--box:light-dark(#f4f5f8,#171a2a);--ln:light-dark(#c9ccd6,#3a3f58)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1240px;margin:0 auto;padding:28px 18px 60px}}
h1{{font:500 clamp(30px,4.4vw,48px)/1.05 Spectral,serif;margin:0 0 12px}}
h2{{font:500 26px/1.15 Spectral,serif;margin:44px 0 8px}}
p{{max-width:70ch;margin:0 0 12px}} .mut{{color:var(--mut)}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:18px;margin:22px 0 8px}}
.two div{{border-top:3px solid var(--ac);padding-top:10px}} .two b{{color:var(--ac)}}
figure{{margin:18px 0 0}} figcaption{{color:var(--mut);font-size:14px;margin-top:8px;max-width:80ch}}
.scroll{{overflow-x:auto}} svg{{display:block;width:100%;height:auto;min-width:760px;color:var(--ink);font-family:Inter,system-ui,sans-serif}}
.gb{{fill:var(--box);stroke:var(--ln)}} .fb{{fill:none;stroke:var(--ac);stroke-width:2}} .nb{{fill:var(--box);stroke:var(--ln)}} .nh{{fill:var(--bg);stroke:var(--ac);stroke-width:2}}
.gt{{font-size:15px;font-weight:600;fill:currentColor}} .gc{{font-size:12px;fill:var(--mut)}} .it{{font-size:12.5px;fill:currentColor}} .id{{fill:var(--mut);font-size:11.5px}}
.ft{{font-size:15px;font-weight:600;fill:var(--ac)}} .fst{{font-size:13px;font-weight:600;fill:currentColor}} .fi{{font-size:12.5px;fill:currentColor}}
.ln{{stroke:currentColor;stroke-width:1.3;fill:none;opacity:.7}} .ll{{font-size:11.5px;fill:var(--mut)}} .rt{{font-size:14px;font-weight:600;fill:currentColor}}
.nt{{font-size:12.5px;font-weight:600;fill:currentColor}} .nid{{font-size:11px;fill:var(--mut)}}
table{{border-collapse:collapse;font-size:14px;min-width:760px;width:100%}} th,td{{padding:6px 8px;border-bottom:1px solid var(--ln);text-align:left}}
th{{font-weight:600;vertical-align:bottom}} th span{{font-weight:400;color:var(--mut);font-size:12px}} td.m{{text-align:center}} td.m b{{display:inline-block;min-width:26px;padding:2px 6px;border-radius:12px;background:var(--ac);color:var(--bg);font-weight:600}}
tr.sg td{{font-weight:600;padding-top:16px;color:var(--ac);border-bottom:0}} td.fid{{color:var(--mut);white-space:nowrap}}
</style></head><body><main>
<h1>Every fact is read through the same {P["ndims"]} dimensions</h1>
<p>The Saessak OLAP model separates <b>what happened</b> (facts) from <b>the context used to read it</b> (dimensions). The same hub, module, variety, LOT and customer keys run through production, environment, quality, sales and AI, so one question – for example yield by variety, by hub, by week – can be asked of any fact.</p>
<div class="two">
<div><b>Dimension</b> – who, where, what, when. Slow-changing reference tables: hub, module, shaft position, variety, product, customer, legal entity, AI model. Each row has a key; facts point to it.</div>
<div><b>Fact</b> – a measured event or number, with keys to its dimensions. One row per harvest, sensor reading, order, sale or AI prediction. Facts are what get added up: kilograms, dollars, hours, error rates.</div>
</div>
<figure><div class="scroll">{P["svg1"]}</div>
<figcaption>Seven dimension groups (DIM-0xx to DIM-6xx) around the {P["nfacts"]} facts, grouped by stage. "Used by" counts how many facts carry at least one key from that group; the core group is used by all {P["nfacts"]} because every fact has a date.</figcaption></figure>
<h2>Two hierarchies carry most of the model</h2>
<p>Place runs from axis to shaft position; crop runs from crop to sale. A LOT joins the two: it is sown in one module, from one seed lot, under one operating rule. Module ID and LOT ID are kept separate.</p>
<figure><div class="scroll">{P["svg2"]}</div>
<figcaption>Outlined boxes are the main chain; grey boxes hang off it. The harvest unit below the shaft is part of the physical design but held inside the position and operating-rule tables, not as a table of its own.</figcaption></figure>
<h2>Which facts use which dimension groups</h2>
<p class="mut">Number of dimension tables from each group that the fact points to. Hover a number to see the tables.</p>
<div class="scroll">{P["matrix"]}</div>
<p class="mut" style="margin-top:18px">Source: Saessak OLAP Field Dictionary v0.9 (2027-01-02). Codes and groupings are proposals, not yet confirmed. Every row in every table also carries data_class (REAL or SYNTHETIC) and simulation_run_id.</p>
</main></body></html>'''
open('design/diagrams/OLAP_Dimension_Map_20261221.html','w').write(page)
