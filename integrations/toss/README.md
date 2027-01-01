# Toss reference code

Small, tested examples of the rules in [document 14](../../docs/architecture/14-toss-integration.md). Not a running service: there are no keys here and nothing calls Toss.

| File | Shows |
| --- | --- |
| `store_sales.py` | Checking a Toss Place event signature; turning store orders into FACT-033 rows; kg of microgreens from the recipe table |
| `homepage_orders.py` | Homepage order, payment confirmation, events, refunds, FACT-013 rows |
| `reservations.py` | Premium store and buffet reservations: seat hold, full prepayment, refund rule, no-show, FACT-033 and FACT-041 rows, expected guests |
| `tests/` | Repeated, late, forged and changed messages, made-up orders, seats and prices |

```bash
python -m pytest integrations/toss
```

The order format follows the Toss Place Open API documentation as read on 2026-12-30. It has not been run against a real Toss test store. Recipe quantities and parts of the day are PLACEHOLDER values.
