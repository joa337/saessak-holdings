# 13. AI models and decision rules

**Status:** describes the v0.2 models on synthetic data, version 0.3, last updated 2027-01-01 (first version 2026-12-30). No hub is in operation yet.

> Written by `python context/build_context.py` from `ai/saessak_ai/explain.py` and `ai/models/metrics.json`. Do not edit by hand.

What the 11 predictions read and give, what the 13 decisions aim at and refuse, and what happens with the result. All figures come from SYNTHETIC data and say nothing about accuracy on a real farm.

## 1. Predictions

Models learn from the first 120 days of a 180-day simulation. The next 30 days choose the model, the last 30 days test it, and a separate 110-day simulation with other random numbers and another season decides whether it is released. A model that does not beat the simple rule there is not used.

WAPE is total error as a share of the total; lower is better. AUC measures ranking: 0.5 is chance, 1.0 is perfect. Trained models use gradient boosting.

| Prediction | Reads | Gives | Ahead | Model error | Simple rule error | In use | Serves |
|---|---|---|---|---|---|---|---|
| Yield (`YIELD`) | Variety, recipe, module type and cycle; seed test and seed weight; germination counted on day 3; temperature and humidity in the dark stage | kg per crate, with a range | From day 3 to harvest | 0.5% | 1.9% | Trained model | Production allocation, Inter-hub transfer, Shipment plan |
| Quality grade (`QUALITY`) | Variety, recipe, module type and cycle; seed test and seed weight; germination counted on day 3; temperature and humidity in the dark stage | Chance of a grade below A | From day 3 to harvest | AUC 0.66 | AUC 0.65 | Trained model | No decision yet; shown to people |
| Growth (`GROWTH`) | Variety, recipe, module type and cycle; seed test and seed weight; germination counted on day 3; temperature and humidity in the dark stage; the light stage so far | Plant height in mm | 3 days | not better | 4.0% | Simple rule: variety average | No decision yet; shown to people |
| Contamination risk (`CONTAM`) | Latest hygiene readings by zone, results above the limit in 28 days, floor, cleanliness class, door breaches | Risk ranking of zones | 7 days | AUC 0.73 | AUC 0.71 | Simple rule: latest reading against its limit | No decision yet; shown to people |
| Demand (`DEMAND`) | Day of the week, days ahead, averages of the last 3, 7 and 14 days, the same weekday in recent weeks, trend and spread | kg per hub and product, with a range | 1 to 62 days | 13.4% | 14.4% | Trained model | Production allocation, Inter-hub transfer, Shipment plan |
| Store menu demand (`POS_DEMAND`) | Day of the week, days ahead, averages of the last 3, 7 and 14 days, the same weekday in recent weeks, trend and spread | Items per store and menu item, with a range | 1 to 2 days | 13.3% | 14.6% | Trained model | Store replenishment quantity, Kitchen and bakery batch plan |
| Ingredient use (`INGR_USE`) | Day of the week, days ahead, averages of the last 3, 7 and 14 days, the same weekday in recent weeks, trend and spread | kg per store room and material, with a range | 1 to 7 days | not better | 6.0% | Simple rule: same-weekday average | Ingredient and seed reorder |
| Eggs collected (`EGG_LAY`) | Day of the week, days ahead, averages of the last 3, 7 and 14 days, the same weekday in recent weeks, trend and spread; age of the flock | Eggs per flock, with a range | 1 and 7 days | 2.1% | 3.5% | Trained model | Range rotation and house turnover timing |
| Fertilizer output (`FERT_OUT`) | Output on the same weekday in recent weeks | kg per hub | 1 to 14 days | not better | 24.0% | Simple rule: same-weekday average | Fertilizer batch mix |
| Logistics center order lines (`LC_WORKLOAD`) | Order lines on the same weekday in recent weeks | Order lines per delivery wave | 1 day | not better | 2.6% | Simple rule: same-weekday average | Wave and pick plan, AMR pick and put-away task |
| Delivery wave on time (`ON_TIME`) | Delivery wave records | Share of deliveries on time | 1 day | nothing to learn from: every value in the data is 100 | – | Not used | No decision yet; shown to people |

The separate simulation also decides the release, so its scores are slightly favourable. A model for contamination also needs at least 30 results above the limit to learn from; there are 8.

## 2. Decisions

The 13 decisions are planning rules that use the predictions. None is a trained model, and none solves a mathematical optimisation: there is an aim and a rule, not an objective function that is minimised. Their effect on lost sales, waste and cost has not been measured yet.

The rules already stay inside the limits. The safety check (`ai/saessak_ai/safety.py`) runs again on every proposal, so a wrong rule or a plan changed by a person is stopped as well. It reads capacity, stock and setpoint limits from the database, never from the proposal, and adds up everything that shares one module or one stock. A new proposal is stored as Pending, a stopped one as Rejected with the reason. While the models are in development a person decides on every proposal, also on the types that DIM-504 lets run without approval after release.

| Decision | Aim | Rule | Stopped when | Not in the code yet |
|---|---|---|---|---|
| Production allocation (`ALLOC`) | Few lost sales without growing a surplus | Expected orders on harvest day, plus a safety margin, minus half of the stock expected to be left, divided by the expected yield. Over capacity, every crop is cut by the same share. | More crates than the module holds, for one crop or all crops together, or not a whole harvest bundle | Profit by crop and hygiene risk |
| Environment adjustment (`ENV`) | Growing conditions close to the recipe | If the 3-day average is off target by more than half of the allowed margin, the setpoint moves the other way, but only by the share of such deviations that has lasted in the past month. Random day-to-day changes are left alone. | A setpoint outside the recipe limits | Energy cost |
| Shipment plan (`SHIP`) | Few lost sales tomorrow | Expected orders for tomorrow, in whole boxes, up to the stock and the morning harvest. | More than the available stock | Cargo temperature |
| Inter-hub transfer (`TRANSFER`) | Few lost sales between paired hubs | One hub’s spare stock covers the shortage of its paired hub, in whole boxes. | Hubs that are not a pair, or more than the sender can spare | Transport cost |
| Floor-5 AMR dispatch order (`AMR_INPUT`) | Every new crate placed before the next descent | The crop that fills the most shafts goes up first; five rows are placed at once. | Placing takes longer than 24 hours | Real robot cycle times |
| Kitchen and bakery batch plan (`KITCH_PLAN`) | Kitchen batches that match store sales | Expected menu sales two days ahead times the recipe. | A product without a recipe on file | Kitchen capacity and food safety holds |
| Store replenishment quantity (`STORE_REPL`) | Stores do not run out | Tomorrow’s expected menu sales times the recipe, minus the stock in the store. With delivery every two days it must cover the days until the following delivery; the current rule covers one day and is still to be changed. | More than the store can use within the shelf life | Storage space in the store |
| Ingredient and seed reorder (`PO_REORDER`) | Ingredients never run out | When stock falls below 3 days of expected use, order up to 7 days. | A supplier that is not approved | Seed orders (today only a rule in the simulator), price comparison and receiving inspection |
| Wave and pick plan (`LC_WAVE`) | Picking work known before the shift | Expected order lines per delivery wave, picked by robots in the fresh zone and by people elsewhere. | Fresh food and bread in one wave | Separation of storage zones |
| AMR pick and put-away task (`LC_AMR_TASK`) | Oldest stock leaves first | Robots pick the oldest sellable harvest first. | Robot work outside the fresh zone | Zone access rules |
| Delivery route and vehicle (`ROUTE`) | Enough vehicles for each wave | Weight divided by 800 kg per vehicle, rounded up. The order of stops is not calculated. | Fresh food and bread in one vehicle | Order of stops, driver hours and cargo temperature |
| Range rotation and house turnover timing (`FLOCK_RANGE`) | Hens outdoors when it is safe, houses renewed on time | Range open from March to October. Houses due for renewal within 14 days are listed. | An open range from November to February, the avian influenza season | Official disease alerts |
| Fertilizer batch mix (`FERT_BATCH`) | Farm residues turned into fertilizer | Mix in the same shares as the last 28 days, for the expected output. | Release before the quality result is a pass | Nutrient targets |

### Example: one sowing decision

Green pea at the simulated Gongju hub, planned on the evening of 1 October 2027 for harvest on 11 October:

1. Expected orders on harvest day: 635 kg.
2. Safety margin: plus 210 kg. Half of the 266 kg expected to be left in stock: minus 133 kg. Needed: 712 kg.
3. Expected yield 1.301 kg per crate, so 547 crates.
4. All seven microgreens together need more than the 3,200 crates the module takes in a day, so each is cut to 82%: 448 crates, a whole number of 8-crate bundles.
5. The safety check passes. The proposal waits for a person.

The same day can be replayed at https://saessakholdings.com/experience/.

## 3. After approval

| Step | Status | Content |
|---|---|---|
| Proposal stored | Built | Every proposal is saved with its full detail and model version. Stopped proposals are saved with the reason. |
| A person approves | Designed, not built | The approver and the decision are recorded. The approval screen for daily operation is not built yet. |
| The site carries it out | Designed, not built | The plan is stored on site first, then executed. The controllers refuse anything outside their limits. |
| The result returns | Designed, not built | Executed, refused or failed, with the measured value, linked to the same decision number. |
| Prediction meets result | Designed, not built | Predicted and measured values are kept apart and compared every day. A growing error starts new training. |

Fields that carry the loop: FACT-018 `based_on_prediction_id`, `approval_status`, `approved_by_key`, `execution_ref`; FACT-005 `decision_id`, `execution_status`, `executed_value`; FACT-017 `predicted_value`, never written into a measured field. See [06](06-process-flows.md) and [12](12-physical-ai-execution.md).

## 4. Testing again with real data (plan)

None of this has happened yet, because no farm is operating. The pilot supplies equipment records; yield, quality and demand need operating data from the first hub in Gongju.

1. **Test before training.** The models trained on simulated data are first scored on real days as they are. This shows the gap between simulation and farm.
2. **Train on real data.** Real and simulated records stay separate. Later real days are kept back for the test.
3. **Beat two rivals.** A new model has to beat both the simple rule and the model in use, on real days it has not seen. Its range should hold in about 9 of 10 cases.
4. **Run in the shadow.** It predicts every day next to the current method, but no plan uses it.
5. **A person releases it.** Only then is it used, and the daily comparison goes on. If it gets worse, the simple rule returns.
