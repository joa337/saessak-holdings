"""Toss Place (store POS) orders -> FACT-033 day summary -> microgreens used. Reference code, standard library only.

The network calls are left out on purpose: the caller fetches orders with GET .../order/orders/{orderId} or /by-cursor
and passes them in. Field names of the input are those of the Toss Place Open API order model.
"""
import csv
import glob
import hashlib
import hmac
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KST = timezone(timedelta(hours=9))
MAX_SKEW_MS = 5 * 60 * 1000  # PLACEHOLDER: Toss recommends rejecting old timestamps, without giving a value
DAY_PARTS = ((11, 'BREAKFAST'), (15, 'LUNCH'), (17, 'AFTERNOON'), (24, 'DINNER'))  # PLACEHOLDER hours
CHANNEL = {'HERE': 'DINE_IN', 'TOGO': 'TAKEOUT', 'PICKUP': 'TAKEOUT', 'DELIVERY': 'DELIVERY'}
PAYMENT = {'CARD': 'CARD', 'BARCODE': 'MOBILE', 'CASH': 'CASH', 'PREPAID_VALUE': 'PREPAID', 'ACCOUNT_TRANSFER': 'TRANSFER'}


def signature_ok(secret, timestamp, raw_body, signature, now_ms):
    """x-toss-signature = 'v1=' + hex(HMAC-SHA256(secret, timestamp + '.' + raw body))."""
    try:
        if abs(now_ms - int(timestamp)) > MAX_SKEW_MS:
            return False
    except (TypeError, ValueError):
        return False
    want = 'v1=' + hmac.new(secret.encode(), timestamp.encode() + b'.' + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(want.encode(), (signature or '').encode())


def master(dim):
    with open(glob.glob(os.path.join(ROOT, 'simulator', 'master', dim + '_*.csv'))[0], encoding='utf-8') as f:
        return list(csv.DictReader(f))


def local(ts):
    """Toss timestamps are UTC, with or without the trailing Z."""
    t = datetime.fromisoformat(ts.replace('Z', '+00:00'))
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(KST)


def payment_type(order):
    """One type per order. A split payment takes the type of its largest approved part; finance uses the payments themselves."""
    paid = [p for p in order['payments'] if p['state'] == 'APPROVED']
    if not paid:
        return 'OTHER'
    p = max(paid, key=lambda x: x['amount'])
    return 'MOBILE' if p.get('easyPayDetails') else PAYMENT.get(p['sourceType'], 'OTHER')


def sale_lines(order):
    """Split an order into sold items. A topping sold as an option is an item of its own. Raises ValueError if money does not add up."""
    out = []
    for li in order['lineItems']:
        q = li['quantity']
        parts = [dict(code=li['item'].get('code'), title=li['item']['title'], units=q, gross=li['itemPrice']['priceValue'] * q)]
        for o in li['optionChoices']:
            n = q * o['quantity']
            if o.get('code') or o['priceValue']:  # free choices without a code (for example "less spicy") are not items
                parts.append(dict(code=o.get('code'), title=o['title'], units=n, gross=o['priceValue'] * n))
        spread(parts, sum(abs(d['amount']) for d in li['appliedDiscounts']))
        for p in parts:
            p['channel'] = CHANNEL.get(li['diningOption'], 'OTHER')
        out += parts
    c = order['chargePrice']
    rest = abs(c['discountAmount']) - sum(p['discount'] for p in out)
    if rest < 0 or sum(p['gross'] for p in out) != c['listPrice']:
        raise ValueError('AMOUNT_MISMATCH')
    spread(out, rest)
    if sum(p['gross'] - p['discount'] for p in out) != c['totalAmount'] - c['tipAmount'] - c['serviceChargeAmount']:
        raise ValueError('AMOUNT_MISMATCH')
    return out


def spread(parts, amount):
    """Share a discount over the parts by what is left to pay on each, to the last won."""
    room = [p['gross'] - p.get('discount', 0) for p in parts]
    total, left = sum(room), amount
    if amount > total:
        raise ValueError('AMOUNT_MISMATCH')
    for p, r in zip(parts, room):
        d = amount * r // total if total else 0
        p['discount'] = p.get('discount', 0) + d
        left -= d
    for p in parts:
        d = min(left, p['gross'] - p['discount'])
        p['discount'] += d
        left -= d


def day_summary(orders, store_id, day):
    """FACT-033 rows of one store and one local day ('2027-03-01'), and the exceptions a person must settle before the day closes.

    The day is always computed again from all of its orders, so repeated, late or out-of-order events cannot count twice.
    """
    menu = {m['menu_item_id'] for m in master('DIM-410')}
    rows, seen, exceptions = {}, defaultdict(set), []
    for o in {o['id']: o for o in sorted(orders, key=lambda o: local(o['updatedAt']))}.values():  # newest copy of each order
        t = local(o['createdAt'])
        if o['orderState'] != 'COMPLETED' or t.date().isoformat() != day:
            continue
        try:
            lines = sale_lines(o)
        except ValueError as e:
            exceptions.append(dict(order=o['id'], reason=str(e)))
            continue
        for p in lines:
            if p['code'] not in menu:
                exceptions.append(dict(order=o['id'], reason='UNKNOWN_MENU_CODE', item=p['title'], code=p['code']))
                continue
            part = next(n for h, n in DAY_PARTS if t.hour < h)
            k = (p['code'], part, p['channel'], payment_type(o))
            r = rows.setdefault(k, dict(store_id=store_id, date_key=int(day.replace('-', '')), menu_item_id=k[0], day_part=k[1], order_channel=k[2],
                                        payment_type=k[3], receipts=0, items_sold=0, gross_amount_local=0, discount_local=0, net_amount_local=0))
            seen[k].add(o['id'])
            r['receipts'] = len(seen[k])
            r['items_sold'] += p['units']
            r['gross_amount_local'] += p['gross']
            r['discount_local'] += p['discount']
            r['net_amount_local'] += p['gross'] - p['discount']
    return [rows[k] for k in sorted(rows)], exceptions


def microgreens_kg(rows):
    """Units sold x recipe (DIM-410 -> DIM-411 -> DIM-412), fresh microgreens served at the store only. Recipe quantities are PLACEHOLDER."""
    bom = {m['menu_item_id']: m['recipe_bom_key'] for m in master('DIM-410')}
    per = {b['recipe_bom_key']: float(b['output_qty']) for b in master('DIM-411')}
    product = {str(int(float(p['product_key']))): p['product_id'] for p in master('DIM-010')}
    use = defaultdict(float)
    comp = [c for c in master('DIM-412') if c['is_sprout'] == 'True']
    for r in rows:
        for c in comp:
            if c['bom_key'] == bom[r['menu_item_id']]:
                use[product[str(int(float(c['product_key'])))]] += r['items_sold'] * float(c['qty_per_output']) / per[c['bom_key']]
    return {k: round(v, 3) for k, v in sorted(use.items())}
