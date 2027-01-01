"""What each prediction reads and serves, and what each decision aims at, does and refuses.

One source for the public context, document 13 and the website. It describes plan.py and safety.py as they are:
change it together with them. None of the 13 planners is a trained model or a mathematical optimiser; each is a rule.
"""
_LOT = 'Variety, recipe, module type and cycle; seed test and seed weight; germination counted on day 3; temperature and humidity in the dark stage'
_SER = 'Day of the week, days ahead, averages of the last 3, 7 and 14 days, the same weekday in recent weeks, trend and spread'

# prediction: input, decisions that use it, how far ahead
PREDICTION = {
    'YIELD': dict(input=_LOT, output='kg per crate, with a range', ahead='From day 3 to harvest', used_by=['ALLOC', 'TRANSFER', 'SHIP']),
    'QUALITY': dict(input=_LOT, output='Chance of a grade below A', ahead='From day 3 to harvest', used_by=[]),
    'GROWTH': dict(input=_LOT + '; the light stage so far', output='Plant height in mm', ahead='3 days', used_by=[]),
    'CONTAM': dict(input='Latest hygiene readings by zone, results above the limit in 28 days, floor, cleanliness class, door breaches', output='Risk ranking of zones', ahead='7 days', used_by=[]),
    'DEMAND': dict(input=_SER, output='kg per hub and product, with a range', ahead='1 to 62 days', used_by=['ALLOC', 'TRANSFER', 'SHIP']),
    'POS_DEMAND': dict(input=_SER, output='Items per store and menu item, with a range', ahead='1 to 2 days', used_by=['STORE_REPL', 'KITCH_PLAN']),
    'INGR_USE': dict(input=_SER, output='kg per store room and material, with a range', ahead='1 to 7 days', used_by=['PO_REORDER']),
    'EGG_LAY': dict(input=_SER + '; age of the flock', output='Eggs per flock, with a range', ahead='1 and 7 days', used_by=['FLOCK_RANGE']),
    'FERT_OUT': dict(input='Output on the same weekday in recent weeks', output='kg per hub', ahead='1 to 14 days', used_by=['FERT_BATCH']),
    'LC_WORKLOAD': dict(input='Order lines on the same weekday in recent weeks', output='Order lines per delivery wave', ahead='1 day', used_by=['LC_WAVE', 'LC_AMR_TASK']),
    'ON_TIME': dict(input='Delivery wave records', output='Share of deliveries on time', ahead='1 day', used_by=[]),
}

# what is used where no trained model was released
SIMPLE = {'INGR_USE': 'Same-weekday average', 'GROWTH': 'Variety average', 'CONTAM': 'Latest reading against its limit', 'FERT_OUT': 'Same-weekday average', 'LC_WORKLOAD': 'Same-weekday average'}

# decision: aim, rule (what the code does), refuses (what the gate stops), not_yet (named in DIM-504 or needed later, not in the code)
DECISION = {
    'ALLOC': dict(aim='Few lost sales without growing a surplus', rule='Expected orders on harvest day, plus a safety margin, minus half of the stock expected to be left, divided by the expected yield. Over capacity, every crop is cut by the same share.',
                  refuses='More crates than the module holds, for one crop or all crops together, or not a whole harvest bundle', not_yet='Profit by crop and hygiene risk'),
    'AMR_INPUT': dict(aim='Every new crate placed before the next descent', rule='The crop that fills the most shafts goes up first; five rows are placed at once.',
                      refuses='Placing takes longer than 24 hours', not_yet='Real robot cycle times'),
    'ENV': dict(aim='Growing conditions close to the recipe', rule='If the 3-day average is off target by more than half of the allowed margin, the setpoint moves the other way, but only by the share of such deviations that has lasted in the past month. Random day-to-day changes are left alone.',
                refuses='A setpoint outside the recipe limits', not_yet='Energy cost'),
    'TRANSFER': dict(aim='Few lost sales between paired hubs', rule='One hub’s spare stock covers the shortage of its paired hub, in whole boxes.',
                     refuses='Hubs that are not a pair, or more than the sender can spare', not_yet='Transport cost'),
    'SHIP': dict(aim='Few lost sales tomorrow', rule='Expected orders for tomorrow, in whole boxes, up to the stock and the morning harvest.',
                 refuses='More than the available stock', not_yet='Cargo temperature'),
    'LC_WAVE': dict(aim='Picking work known before the shift', rule='Expected order lines per delivery wave, picked by robots in the fresh zone and by people elsewhere.',
                    refuses='Fresh food and bread in one wave', not_yet='Separation of storage zones'),
    'LC_AMR_TASK': dict(aim='Oldest stock leaves first', rule='Robots pick the oldest sellable harvest first.',
                        refuses='Robot work outside the fresh zone', not_yet='Zone access rules'),
    'ROUTE': dict(aim='Enough vehicles for each wave', rule='Weight divided by 800 kg per vehicle, rounded up. The order of stops is not calculated.',
                  refuses='Fresh food and bread in one vehicle', not_yet='Order of stops, driver hours and cargo temperature'),
    'STORE_REPL': dict(aim='Stores do not run out', rule='Tomorrow’s expected menu sales times the recipe, minus the stock in the store. With delivery every two days it must cover the days until the following delivery; the current rule covers one day and is still to be changed.',
                       refuses='More than the store can use within the shelf life', not_yet='Storage space in the store'),
    'KITCH_PLAN': dict(aim='Kitchen batches that match store sales', rule='Expected menu sales two days ahead times the recipe.',
                       refuses='A product without a recipe on file', not_yet='Kitchen capacity and food safety holds'),
    'PO_REORDER': dict(aim='Ingredients never run out', rule='When stock falls below 3 days of expected use, order up to 7 days.',
                       refuses='A supplier that is not approved', not_yet='Seed orders (today only a rule in the simulator), price comparison and receiving inspection'),
    'FLOCK_RANGE': dict(aim='Hens outdoors when it is safe, houses renewed on time', rule='Range open from March to October. Houses due for renewal within 14 days are listed.',
                        refuses='An open range from November to February, the avian influenza season', not_yet='Official disease alerts'),
    'FERT_BATCH': dict(aim='Farm residues turned into fertilizer', rule='Mix in the same shares as the last 28 days, for the expected output.',
                       refuses='Release before the quality result is a pass', not_yet='Nutrient targets'),
}

# what exists today and what is designed only
LOOP = [
    ('BUILT', 'Proposal stored', 'Every proposal is saved with its full detail and model version. Stopped proposals are saved with the reason.'),
    ('DESIGNED', 'A person approves', 'The approver and the decision are recorded. The approval screen for daily operation is not built yet.'),
    ('DESIGNED', 'The site carries it out', 'The plan is stored on site first, then executed. The controllers refuse anything outside their limits.'),
    ('DESIGNED', 'The result returns', 'Executed, refused or failed, with the measured value, linked to the same decision number.'),
    ('DESIGNED', 'Prediction meets result', 'Predicted and measured values are kept apart and compared every day. A growing error starts new training.'),
]
REVALIDATE = [
    ('Test before training', 'The models trained on simulated data are first scored on real days as they are. This shows the gap between simulation and farm.'),
    ('Train on real data', 'Real and simulated records stay separate. Later real days are kept back for the test.'),
    ('Beat two rivals', 'A new model has to beat both the simple rule and the model in use, on real days it has not seen. Its range should hold in about 9 of 10 cases.'),
    ('Run in the shadow', 'It predicts every day next to the current method, but no plan uses it.'),
    ('A person releases it', 'Only then is it used, and the daily comparison goes on. If it gets worse, the simple rule returns.'),
]
RELEASE_RULE = ('Models learn from the first 120 days of a 180-day simulation. The next 30 days choose the model, the last 30 days test it, and a separate 110-day simulation with other random numbers and another season decides whether it is released. '
                'A model that does not beat the simple rule there is not used.')
