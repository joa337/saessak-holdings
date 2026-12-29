# 14. Toss integration: store sales, homepage orders and reservations

**Status:** proposal (2026-12-30). Decided by the founder: stores and the homepage both use Toss, and store sales and homepage direct supply orders come in by API, and reservations are part of the design. Everything else here is a proposal unless marked as decided. Nothing is running, and there is no contract with Toss yet. Toss facts were read in Toss's public documentation on 2026-12-30.

## In one minute

* **Two Toss products, one door.** Store tills run on Toss Place (Toss POS). Homepage orders are paid through Toss Payments. Both send their events to our public API, which passes them to the right team server.
* **An event is only a bell.** When it rings, our server reads the order or payment from Toss itself. Lost, repeated, late or forged events therefore cannot create or double a sale.
* **Menu items become microgreens.** Toss reports "2 bibimbap". Our recipe table turns that into kg per variety, which drives store replenishment and then sowing.
* **Reservations tell demand early.** Premium store and buffet reservations are in the design; the screen comes later.
* **Homepage orders are already in kg.** A 5 kg box ordered is a 5 kg demand; no recipe is needed.

```mermaid
flowchart LR
  subgraph T["Toss"]
    TP["Toss Place<br/>store POS"]
    PG["Toss Payments<br/>online checkout"]
  end
  ST["Each store<br/>till and card terminal"] --> TP
  HP["Homepage<br/>direct supply order"] --> PG
  TP -- "signed event" --> API["Public API<br/>checks, queues, stores nothing"]
  PG -- "event" --> API
  HP -- "order" --> API
  API --> POS["Store POS server"]
  API --> ORD["Order and customer server"]
  POS -- "reads the order" --> TP
  ORD -- "confirms, reads, refunds" --> PG
  POS -- "FACT-033 store day" --> P["National data platform"]
  ORD -- "FACT-013 order" --> P
  P --> D["Microgreens demand<br/>by variety and hub"]
  D --> R["Store replenishment<br/>and sowing proposal"]
```

A phone-friendly drawing: [`design/diagrams/Toss_Integration_20261230.html`](../../design/diagrams/Toss_Integration_20261230.html). API: [`design/api/sales-intake-api.yaml`](../../design/api/sales-intake-api.yaml). Reference code with tests: [`integrations/toss/`](../../integrations/toss/).

## What Toss offers

| Need | Toss product | What the documentation says |
| --- | --- | --- |
| Store orders and payments by API | Toss Place Open API | Server-to-server reading of [orders](https://docs.tossplace.com/reference/open-api/order/order-methods.html), [payments](https://docs.tossplace.com/reference/open-api/payment.html) and [menu](https://docs.tossplace.com/reference/open-api/catalog.html), per store (`merchantId`), with an access key and a secret key |
| Know at once when something is sold | Toss Place webhooks | [Signed events](https://docs.tossplace.com/reference/open-api/webhook.html) for orders, payments and menu changes. One address serves every store. Events can arrive more than once |
| Speed limit | Toss Place Open API | [10 calls a second per store, up to 100 saved up](https://docs.tossplace.com/reference/open-api/common.html) |
| Large history files | Toss Place Data Export | [CSV export, for approved apps only](https://docs.tossplace.com/reference/open-api/data-export.html) |
| Take money on the homepage | Toss Payments widget and confirm API | [Our server must check the amount, then confirm](https://docs.tosspayments.com/guides/v2/get-started/llms-quick-reference); refunds can be partial |
| Payment events | Toss Payments webhooks | [Sent again up to 7 times](https://docs.tosspayments.com/en/webhooks) until our server answers 200. That page describes no signature for payment events, so we always read the payment again |
| Daily check of money | Toss Payments transaction and settlement queries | [`GET /v1/transactions` and `GET /v1/settlements`](https://docs.tosspayments.com/reference) |

The Open API reads store sales; it does not approve card payments. That stays between the till, the terminal and Toss.

## Flow A: a sale in a store

1. The customer pays at the till. Toss Place holds the order.
2. Toss Place sends an event to `POST /webhooks/toss-place`. The public API checks the signature and the time, drops a repeated `x-toss-webhook-id`, queues the store and order number, and answers at once.
3. The store POS server reads the order from Toss with `GET .../order/orders/{orderId}`.
4. It turns each item and topping into our menu code and adds the order to that store's day.
5. About every 15 minutes, and once after closing, it sends the whole day to `PUT /sales/pos-days/{storeId}/{date}`. The platform replaces the earlier copy in FACT-033.
6. Every hour (PLACEHOLDER) and at closing, it also asks Toss for the list of changed orders (`/by-cursor`). This finds sales whose event was lost.
7. The day closes when the exceptions below are settled.

### Codes that must match

| Ours | Toss | Rule |
| --- | --- | --- |
| Store (DIM-608 `store_id`) | `merchantId` | One mapping table on the store POS server, with start and end dates. It is not the store number used to log in to the till |
| Menu item (DIM-410 `menu_item_id`) | Item `code` | Typed into Toss for every item, for example `MN-EV-BIB`. The code is optional at Toss, and an order line carries no item number, so without the code only the name is left |
| Topping (DIM-410) | Option choice `code` | A topping such as `MN-EV-TOP-PORK` counts as an item of its own |
| Order channel | `diningOption` | HERE = DINE_IN; TOGO and PICKUP = TAKEOUT; DELIVERY = DELIVERY |
| Payment type | `sourceType`, `easyPayDetails` | Card, cash and transfer as they are; easy pay and barcode = MOBILE; prepaid value = PREPAID. A split payment takes the type of its largest part; finance uses the payments themselves |
| Day and time | UTC | Turned into Korea time first, then into day and part of the day |

The menu itself is entered in Toss by file upload; the [Toss FAQ](https://docs.tossplace.com/guide/pos-integration/faq.html) says there is no API to create or change items. The store POS server compares the Toss menu with DIM-410 every night and on each menu event, and reports missing or unknown codes before the store opens.

### Exceptions a person settles

| Exception | What happens |
| --- | --- |
| Unknown menu code | The rest of the order counts; the item waits for the store operations lead, and the day stays open |
| Items do not add up to the charged amount | The order waits; it is not guessed |
| Cancelled after the day closed | The day of the sale is computed again and sent with a higher version |
| Toss cannot be reached | The till keeps selling with Toss; our server catches up from the list of changed orders |

## Flow B: a direct supply order on the homepage

| Who orders | Price | Payment |
| --- | --- | --- |
| Customer without an agreement | Public price per 5 kg box (planned, not announced) | Toss Payments at the time of order |
| Direct supply customer with an agreement (DIM-413), signed in | Price in the agreement | Toss Payments, or a monthly invoice if the agreement says so |

1. The customer chooses the area, varieties and number of 5 kg boxes. The homepage sends products and boxes, never a price.
2. The order server checks the area and computes the amount from its own price list, stores the order as `RECEIVED` and gives it one order number.
3. The Toss widget opens with that order number plus the number of the try, for example `ORD-20270301-000451-P1`. A failed try gets `-P2`, so it never blocks the order.
4. The browser returns with `paymentKey`, `orderId` and `amount`. The order server compares them with its own record. A changed amount is refused before any money moves.
5. The order server calls `POST /v1/payments/confirm` with its secret key and an `Idempotency-Key`. Pressing twice pays once.
6. The order becomes `CONFIRMED` and goes to the logistics center and delivery as in [11](11-operational-systems.md). FACT-013 gets one row per line, without name, address or phone.
7. If the browser closes before step 4, Toss has not been asked to confirm, so nothing is charged and the order stays open. If the answer to step 5 is lost, the payment event or the nightly check completes the order.
8. A line cancelled before the cut-off, or a box that could not be delivered, is refunded as exactly that line.

Virtual accounts (pay later by bank transfer) are left out at first, because the order would have to wait for the money.

| Toss Payments status | `payment_status` in FACT-013 |
| --- | --- |
| READY, IN_PROGRESS, WAITING_FOR_DEPOSIT | READY |
| DONE | APPROVED |
| PARTIAL_CANCELED | REFUNDED on the cancelled lines, APPROVED on the others |
| CANCELED | REFUNDED |
| ABORTED, EXPIRED | The try failed; the order stays READY for the next try |

## Flow C: premium store and buffet reservations

Added on 2026-12-30 at the founder's request. This is the design and the data structure; the reservation screen comes later, when the stores are planned.

### Rules

| Rule | Buffet | Premium store |
| --- | --- | --- |
| Payment | Paid in full in advance, not a deposit (**decided**, 2026-11-16) | Seats only, paid at the till (proposal) |
| Menu | The special of that day: Hanwoo, sashimi or vegan. The company sets the rotation and guests choose a day (**decided**) | Chosen at the store |
| Where to book | One national reservation service (**decided**) | The same service (proposal) |
| Seats | Hall tables for 2 or 4, a room for 8, and flexible rooms for 10 and 20 that join into 20 or 40 (**decided**) | Tables of the store |
| Free cancellation | Until one week before the visit (**decided**) | Any time (proposal) |
| Later cancellation or no-show | Keep up to 40%, refund the rest (proposal) | No charge (proposal) |
| Groups of 8 or more | As above | Pay in advance like the buffet (proposal, not in the reference code) |

The 40% follows the Korean consumer dispute standard, whose December 2025 revision allows [up to 40% of the total for restaurants that prepare food for reservations, and up to 20% for other restaurants](https://www.korea.kr/news/policyNewsView.do?newsId=148956738). The amounts must be told to the guest before booking. It is a guideline, not a fixed rule; ask a legal adviser before launch, and also whether our buffet counts as a reservation-based restaurant.

### Steps

1. The guest chooses store, day, time and number of guests. The server holds the seats for 10 minutes (PLACEHOLDER).
2. **Buffet:** the guest pays the full amount through Toss Payments, with the same checks as Flow B. The seats are booked only after payment. If the hold ended and the seats are gone, the payment is refused before money moves. **Premium store:** the seats are booked at once.
3. The store sees its reservations of the day in the staff portal. The kitchen and the sales forecast see only the number of guests per menu item.
4. Staff mark the guests as arrived, with the number who came. After closing, the rest become no-shows.
5. The platform keeps FACT-041: guests booked and arrived, times, amounts and status. No name or phone.

### How a visit meets the till

Toss POS has a [reservation function of its own](https://tossplace.com/product/booking), entered by staff at the till. We found no API for it in the Open API documentation, so the homepage reservation is kept on our order server.

| | Buffet | Premium store |
| --- | --- | --- |
| Where the money is taken | Toss Payments, in advance | Toss POS, at the visit |
| How it reaches store sales (FACT-033) | Our server adds the guests who came to the store day once: order channel RESERVATION, payment type PREPAID. The buffet cover is **not** rung up at the till, so it cannot count twice | Through the till like any other sale |
| Extra drinks or dishes | Through the till | Through the till |
| Link between reservation and receipt | Not needed | Staff enter the till order number when the guests sit down (`till_order_no`). If it is missing, sales are still right; only the comparison of booked and sold is lost |

A till order in the Open API has a memo field. If a note typed at the till comes back in it, the reservation number could be matched automatically. This has to be tried in a test store.

### From guests to microgreens

```text
Buffet guests expected  = (booked now + usually still to come) x share who come
Premium guests expected = usual guests + (booked now - usually booked by now) x share who come
Need in kg              = guests expected x recipe quantity
```

Reservations are the only way into the buffet, so they are its forecast. Premium stores also have walk-in guests, who are already in the sales forecast; only the difference from a normal day is added, so nobody is counted twice.

| Known before the visit | What can still change |
| --- | --- |
| About 10 days or more (9 days of growing and a day to deliver) | Sowing of 9-day microgreens. Buffet guests can still cancel free of charge at this point, so the plan uses expected guests, not booked guests |
| 7 days | Buffet numbers become firm; ingredient purchases |
| 1 to 2 days | Kitchen batches and store replenishment |

Leafy greens with a 31-day cycle are sown before most reservations arrive, so reservations help little there. The stored booking and cancellation times show, after the first months, how many guests usually book how early. Until then the shares are PLACEHOLDER. Neither the AI models nor the simulator use reservations yet.

### Guest data

Name and phone stay on the order and customer server. The store sees the name for the day only. For a premium reservation they are deleted 30 days after the visit (PLACEHOLDER). A prepaid buffet reservation is a contract with a payment, so its records are kept separately for five years like those of an order ([11](11-operational-systems.md)).

## From sales to microgreens demand

```text
Store demand (kg per variety)  = units sold (FACT-033) x recipe quantity (DIM-411, DIM-412)
Homepage demand (kg per variety) = boxes ordered (FACT-013) x 5
```

Store demand feeds store replenishment and the sales forecast; both feed the sowing proposal, which a person approves ([06](06-process-flows.md), [13](13-ai-models.md)). Microgreens baked into bread are counted at the bakery (FACT-032), not again at the till.

**The recipe quantities are still placeholders.** Toss tells us how many bowls were sold, not how many grams went into them. The recipe has to come from the kitchen, and then real stock counts test it:

```text
kg really used = opening stock + delivered - wasted - returned - closing count     (FACT-034)
kg by recipe   = units sold x recipe quantity                                      (FACT-034 used_qty)
```

If the two differ in the same direction week after week (`count_variance` in FACT-034), the recipe is wrong, not the sales. After four weeks (PLACEHOLDER) the kitchen lead corrects it with a new dated version. Example with the placeholder recipe: 100 bowls of bibimbap at 4 varieties x 20 g = 8 kg. If the stores really used 10 kg, a bowl holds 100 g, not 80 g.

## Safety

| Risk | Protection |
| --- | --- |
| Forged store event | Signature checked on the raw message with the webhook secret; old timestamps refused |
| Forged payment event | Changes nothing by itself; the payment is read from Toss |
| Price changed in the browser | Amount computed and compared on our server |
| Double counting | Order numbers, idempotency keys, and whole-day replacement |
| Leaked keys | Toss secret keys only in the secret store of the server that uses them; never in the homepage, the repository or a chat. Store keys and payment keys are separate |
| Personal data | Cash receipt numbers, card details and orderer details from Toss are removed on arrival. Buyer name, phone and address stay on the order server |
| Reading other orders | A guest needs the order's random token; the order number alone opens nothing |

**Nightly check.** The order server compares yesterday's Toss transactions with its paid orders, and finance compares the settlement with both. Differences go to the finance lead.

## Other countries

The two servers talk to Toss through one adapter each: "read store orders" and "take, read and refund a payment". Our own order, store day and API stay the same in every country. Where Toss is not available, only the adapter is replaced. The documentation we read does not say whether a foreign company can use either product.

## Build order

| Step | What | Needs |
| --- | --- | --- |
| 1 | Homepage payment with Toss test keys, no money moves | Developer sign-up. [Test keys work before the payment application](https://docs.tosspayments.com/reference/using-api/api-keys) |
| 2 | One test store in the Toss Place developer center, our menu codes entered, test orders read by the API | Developer sign-up |
| 3 | Public API, order server and store POS server on the national platform | Build decision |
| 4 | Real homepage orders | Company registration, Toss Payments contract and live keys, online sales registration, announced prices |
| 5 | First real store | Toss POS at the store, live review of our Open API app, app installed by the store with a service code |
| 6 | Reservation screen for premium stores and the buffet | Store plan, seats and rotation, refund rule |
| 7 | Recipe check against stock counts | Four weeks of real sales |

## To confirm with Toss

| Question | Why it matters |
| --- | --- |
| May a company connect its own stores through the Open API? | The Toss FAQ describes it as a service for solution partners |
| What do the Open API, its review and Data Export cost? | No price is in the documentation we read |
| How are option prices, quantity and discounts added up on an order line? | Our code assumes (item + options) x quantity - discounts. This fits the documented example but no formula is given |
| Which merchant tax type fits us? | Toss has separate types for tax-free, taxable and [mixed sales](https://docs.tosspayments.com/guides/v2/learn/tax). Mixed merchants must send the tax-free part of each payment. Ask a tax adviser whether fresh microgreens are tax-free |
| Does a note typed at the till come back in the order's memo field, and is there an API for Toss POS reservations? | Decides whether reservations can be matched to receipts automatically |
| Can Toss Place and Toss Payments be used by our companies abroad? | Decides where an adapter for a local provider is needed |

## Still ours to decide

| Decision | Proposed |
| --- | --- |
| May agreement customers pay by monthly invoice? | Yes, only when the agreement says so; everyone else pays with Toss at the time of order |
| What we keep after a late cancellation or no-show at the buffet | Up to 40%, refund the rest |
| Does a premium store reservation need payment? | No for small tables; full payment in advance from 8 guests |
| Grams of each variety per menu item | From the kitchen, before the first store opens |
| Parts of the day, order cut-off, check intervals | PLACEHOLDER values until the first store runs |
