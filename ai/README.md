# Saessak AI

Prediction and decision models built on the Saessak data model (82 dimensions, 40 facts). One daily run reads the OLAP (Online Analytical Processing) database, predicts, proposes decisions for the next day, passes each one through a safety gate and writes the result to the two AI tables, FACT-017 (predictions) and FACT-018 (decisions).

> **All data so far is synthetic.** The models were trained and tested on simulator output. The scores below show that the pipeline works and that a model can learn the simulator's own rules. They say nothing about accuracy on a real farm. Retrain on Gongju operating data before using any figure.

## How it fits together

```mermaid
flowchart LR
  O[("OLAP database")] --> P["Predictions<br/>11 types, DIM-502"] --> D["Decisions<br/>13 types, DIM-504"] --> S["Safety gate"] --> F[("FACT-017, FACT-018<br/>status Pending")] --> H["A person approves"]
```

Predictions feed each other's decisions along the chain. Expected yield and demand give tomorrow's sowing, sowing gives the floor-5 dispatch order, stock and demand give transfers and shipments, shipments give waves and vehicles, and the menu forecast times the recipe gives kitchen batches, store replenishment and purchasing.

**The models never control equipment.** They write proposals to a table. No program here can send a command to a machine. While the models are in development every decision is `Pending` for a person, including the types that DIM-504 later allows without approval. On site, approved plans go through the store-then-execute path in [document 12](../docs/architecture/12-physical-ai-execution.md); emergency stop and interlocks stay in the controllers.

## Results on data the models had not seen

The models learned from 180 simulated days (January to June 2027, of which the last 60 were kept for choosing and testing). They were then scored on a separate simulation with other random numbers and another season (110 days from September 2027). "Simple rule" is what a planner would do by hand: the average of the same weekday in recent weeks, or the variety average.

Error is WAPE (weighted absolute percentage error): total error as a share of the total. Lower is better.

| Prediction | Model error | Simple rule error | In use |
|---|---|---|---|
| Yield per crate (YIELD) | 0.5% | 1.9% | Trained model |
| Demand (DEMAND) | 13.4% | 14.4% | Trained model |
| Store menu demand (POS_DEMAND) | 13.3% | 14.6% | Trained model |
| Ingredient use (INGR_USE) | – | 6.0% | Simple rule: the model was not better |
| Eggs collected (EGG_LAY) | 2.1% | 3.5% | Trained model |
| Logistics order lines (LC_WORKLOAD) | – | 2.6% | Simple rule: the model was not better |
| Canopy height (GROWTH) | – | 4.0% | Simple rule: the model was not better |
| Fertilizer output (FERT_OUT) | – | 24.0% | Simple rule: the model lost on the separate simulation |

| Prediction | Model AUC | Simple rule AUC | In use |
|---|---|---|---|
| LOT below grade A (QUALITY) | 0.66 | 0.65 | Trained model, weak |
| Contamination by zone (CONTAM) | 0.73 | 0.71 | Simple rule: too few events to learn from (the rule asks for 30) |

AUC (area under the curve) measures ranking: 0.5 is chance, 1.0 is perfect. On-time delivery (ON_TIME) cannot be trained: every simulated delivery is on time. Full figures, including each horizon, are in [`models/metrics.json`](models/metrics.json).

The planners behind the 13 decision types are rules that use these predictions; none is a trained model or a mathematical optimiser. [Document 13](../docs/architecture/13-ai-models.md) lists the aim, the rule and the reasons for refusal of each. Their effect on lost sales, waste and cost has not been measured yet.

## Run it

```
pip install -r ai/requirements.txt
python simulator/run_sim.py --days 180 --events --out sim                                  # training data
python simulator/run_sim.py --days 110 --start 2027-09-01 --seed 11 --events --out sim      # separate test data
cd ai
python -m saessak_ai.train --db <first database> --holdout <second database> --out models
python -m saessak_ai.run --db <database>              # shows what it would write
python -m saessak_ai.run --db <database> --write      # writes FACT-017, FACT-018, DIM-501, DIM-506
SAESSAK_DB=<database> python -m pytest tests
```

If training is slow, set `OMP_NUM_THREADS` to half the number of processor cores.

The models are stored as ONNX (Open Neural Network Exchange) files, an open format that runs on an ordinary computer without a cloud service. They belong to Saessak and are not tied to any AI provider. Training elsewhere, for example on a cloud platform, only has to produce the same files.

## Try it in a browser

https://saessakholdings.com/experience/ runs the yield, quality and demand models with the allocation, shipping and safety rules for one hub, with its microgreens module (SS, 7 varieties) and its salad module (CS-02, 4 varieties), over 11 simulated days. Everything runs in the visitor's browser: no account, no server, no link to any equipment. Two commands write its data:

```
python -m saessak_ai.browser --db <training database> --out ../assets/aimodel.json
python -m saessak_ai.demo --db <holdout database> --tune <tuning database> --out ../assets/aidemo.json --check check.json
```

`check.json` holds this package's own answers for the same days. The page gives the same crates and boxes for all 11 days.

## Rules the code follows

* **No look-ahead.** Nothing after the cut-off day enters a feature. Tests change the future and check that the features stay the same.
* **A model must earn its place.** It is used only if it beats the simple rule on data it did not learn from.
* **Real and synthetic never mix.** Rows carry the `data_class` of the database they came from, and a run on one database uses only that database.
* **Every version is registered.** A run adds its models to DIM-501 as v0.2 next to the v0.1 entries, and its executions to DIM-506.

| File | Role |
|---|---|
| `saessak_ai/registry.py` | Which model serves which prediction and decision type |
| `saessak_ai/olap.py`, `features.py` | Reading the database, building features |
| `saessak_ai/train.py` | Training, choice against the simple rule, export |
| `saessak_ai/predict.py`, `plan.py` | Daily predictions, the 13 planners |
| `saessak_ai/safety.py` | Safety boundaries of DIM-504 as code |
| `saessak_ai/explain.py` | What each prediction reads and each decision aims at and refuses, in words; source of document 13 and the public context |
| `saessak_ai/run.py` | The daily run |
| `saessak_ai/browser.py`, `demo.py` | Models and simulated days for the public AI Experience page |

## Known limits

* Sowing counts on stock left in this hub only as far as the whole network has it. When less than a day of orders is left in all hubs together, they share it in line with their orders. On two simulations with 31-day leafy greens this cut the CS-02 shortage from 42% to 18% and from 39% to 18% of orders, compared with looking at one hub alone; the other modules changed by less than 1%. The shortage remains partly because each hub plans mainly for its own orders.
* The environment rule corrects only the share of a deviation that has lasted in the past 31 days. In three simulations this left humidity alone and brought temperature closer to target than no action (0.28 instead of 0.32 to 0.44 of the allowed margin); the rule before it made humidity twice as bad. On a farm, past readings will already contain the corrections, so this needs a trial with and without the rule.
* DIM-504 names some limits that the code does not check yet: cargo temperature, driver hours, storage space in stores, separation of storage zones and food safety holds. Document 13 lists them by decision.
* Service levels, reorder points, robot cycle and picking times are the simulator's PLACEHOLDER values.
* Transfers follow DIM-504 and are proposed only between complement hubs (DIM-605). The simulator's own rule also sends goods between other hubs, so the two give different transfer lists.
* DIM-303 has no action limits filled in, so the zone risk uses the simulator's placeholder limits.
