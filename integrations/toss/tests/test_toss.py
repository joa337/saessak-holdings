import hashlib
import hmac
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import homepage_orders as H  # noqa: E402
import store_sales as S  # noqa: E402


def order(i, items, at='2027-03-01T03:30:00Z', state='COMPLETED', dining='HERE', pay='CARD', discount=0, updated=None, **pays):
    """items: (code, price, quantity, [(option code, price, quantity)]). All numbers here are made up."""
    li = [dict(diningOption=dining, item=dict(title=c or 'no code', code=c, category=dict(title='x')), itemPrice=dict(priceValue=p), quantity=q,
               optionChoices=[dict(title=oc or 'free', code=oc, priceValue=op, quantity=oq) for oc, op, oq in opts], appliedDiscounts=[]) for c, p, q, opts in items]
    lst = sum(q * (p + sum(a * b for _, a, b in o)) for _, p, q, o in items)
    return dict(id=str(i), orderState=state, createdAt=at, updatedAt=updated or at, lineItems=li, discounts=[],
                chargePrice=dict(listPrice=lst, discountAmount=-discount, tipAmount=0, serviceChargeAmount=0, totalAmount=lst - discount),
                payments=pays.get('payments') or [dict(state='APPROVED', sourceType=pay, amount=lst - discount)])


BIB = ('MN-EV-BIB', 5000, 2, [('MN-EV-TOP-PORK', 2000, 1)])


def test_signature():
    raw = b'{"id":"1"}'
    sig = 'v1=' + hmac.new(b's', b'1000.' + raw, hashlib.sha256).hexdigest()
    assert S.signature_ok('s', '1000', raw, sig, 1000)
    assert not S.signature_ok('s', '1000', raw + b' ', sig, 1000)
    assert not S.signature_ok('s', '1000', raw, sig, 1000 + S.MAX_SKEW_MS + 1)
    assert not S.signature_ok('s', None, raw, None, 1000)


def test_summary_and_microgreens():
    rows, ex = S.day_summary([order(1, [BIB]), order(2, [BIB], discount=1001)], 'STR-GJ-001', '2027-03-01')
    assert not ex and [(r['menu_item_id'], r['items_sold'], r['receipts']) for r in rows] == [('MN-EV-BIB', 4, 2), ('MN-EV-TOP-PORK', 4, 2)]
    assert sum(r['net_amount_local'] for r in rows) == 28000 - 1001 and rows[0]['day_part'] == 'LUNCH'
    assert sum(S.microgreens_kg(rows).values()) == pytest.approx(4 * 0.08)  # 4 varieties x 20 g, PLACEHOLDER recipe


def test_repeats_refunds_and_late_copies_do_not_count_twice():
    a, late = order(1, [BIB]), order(1, [BIB], state='CANCELLED', updated='2027-03-01T05:00:00Z')
    one = S.day_summary([a], 's', '2027-03-01')
    assert S.day_summary([a, a, a], 's', '2027-03-01') == one
    assert S.day_summary([late, a], 's', '2027-03-01')[0] == [] == S.day_summary([a, late], 's', '2027-03-01')[0]


def test_day_is_korean_day():
    o = order(1, [BIB], at='2027-03-01T16:00:00')  # 01:00 on 2 March in Korea, no Z in the text
    assert S.day_summary([o], 's', '2027-03-01')[0] == [] and S.day_summary([o], 's', '2027-03-02')[0]


def test_exceptions_are_reported():
    rows, ex = S.day_summary([order(1, [(None, 3000, 1, []), BIB])], 's', '2027-03-01')
    assert ex[0]['reason'] == 'UNKNOWN_MENU_CODE' and len(rows) == 2
    bad = order(2, [BIB]); bad['chargePrice']['totalAmount'] += 1
    assert S.day_summary([bad], 's', '2027-03-01')[1][0]['reason'] == 'AMOUNT_MISMATCH'


def test_payment_types():
    f = lambda **k: S.payment_type(order(1, [BIB], **k))
    assert f(pay='CASH') == 'CASH' and f(pay='EXTERNAL') == 'OTHER'
    assert f(payments=[dict(state='APPROVED', sourceType='CASH', amount=1), dict(state='APPROVED', sourceType='CARD', amount=9, easyPayDetails={})]) == 'CARD'
    assert f(payments=[dict(state='APPROVED', sourceType='CARD', amount=9, easyPayDetails={'provider': 'x'})]) == 'MOBILE'


class Toss:
    """Stand-in for Toss Payments, not the real service."""
    def __init__(self):
        self.pay, self.done, self.calls = {}, {}, 0

    def __call__(self, method, path, body, headers):
        if method == 'GET':
            return dict(self.pay[path.split('/')[-1]])
        k = headers['Idempotency-Key']
        if k in self.done:
            return self.done[k]
        self.calls += 1
        if path.endswith('confirm'):
            p = self.pay[body['paymentKey']] = dict(paymentKey=body['paymentKey'], orderId=body['orderId'], totalAmount=body['amount'], balanceAmount=body['amount'], status='DONE')
        else:
            p = self.pay[path.split('/')[-2]]
            p['balanceAmount'] -= body['cancelAmount']
            p['status'] = 'PARTIAL_CANCELED' if p['balanceAmount'] else 'CANCELED'
        self.done[k] = dict(p)
        return dict(p)


@pytest.fixture
def srv():
    return H.OrderServer(Toss(), {'PRD-001': 100, 'PRD-002': 200}, {'Sejong': 'GJ-01'})  # made-up prices


def test_order_paid_once(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 2), ('PRD-002', 1)]); w = srv.start_payment(o['order_id'])
    assert w['amount']['value'] == 400 and 6 <= len(w['orderId']) <= 64
    for _ in range(2):
        srv.confirm('pk1', w['orderId'], 400)
    assert srv.toss.calls == 1 and o['order_status'] == 'CONFIRMED' and o['payment_status'] == 'APPROVED'
    with pytest.raises(H.Refused):
        srv.start_payment(o['order_id'])


def test_changed_amount_is_refused(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 2)]); w = srv.start_payment(o['order_id'])
    with pytest.raises(H.Refused):
        srv.confirm('pk1', w['orderId'], 1)
    assert srv.toss.calls == 0 and o['payment_status'] == 'READY'


@pytest.mark.parametrize('area,lines', [('Busan', [('PRD-001', 1)]), ('Sejong', []), ('Sejong', [('PRD-001', 0)]), ('Sejong', [('PRD-001', -1)]), ('Sejong', [('PRD-001', 1.5)]), ('Sejong', [('X', 1)])])
def test_bad_orders(srv, area, lines):
    with pytest.raises(H.Refused):
        srv.create('20270301', area, lines)


def test_webhook_finishes_a_closed_browser_and_ignores_forgery(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 1)]); w = srv.start_payment(o['order_id'])
    srv.toss.pay['pk1'] = dict(paymentKey='pk1', orderId=w['orderId'], totalAmount=100, status='IN_PROGRESS')
    srv.webhook(dict(eventType='PAYMENT_STATUS_CHANGED', data=dict(paymentKey='pk1', status='DONE')))  # says DONE, Toss says not yet
    assert o['payment_status'] == 'READY'
    srv.toss.pay['pk1']['status'] = 'DONE'
    srv.webhook(dict(eventType='PAYMENT_STATUS_CHANGED', data=dict(paymentKey='pk1')))
    assert o['order_status'] == 'CONFIRMED'


def test_failed_try_then_second_try(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 1)]); a = srv.start_payment(o['order_id']); b = srv.start_payment(o['order_id'])
    srv.toss.pay['old'] = dict(paymentKey='old', orderId=a['orderId'], totalAmount=100, status='EXPIRED')
    srv.confirm('new', b['orderId'], 100)
    srv.webhook(dict(eventType='PAYMENT_STATUS_CHANGED', data=dict(paymentKey='old')))
    assert o['payment_key'] == 'new' and o['payment_status'] == 'APPROVED'


def test_line_refund_then_full(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 1), ('PRD-002', 1)]); w = srv.start_payment(o['order_id']); srv.confirm('pk1', w['orderId'], 300)
    srv.cancel_line(o['order_id'], 1, 'short'); srv.cancel_line(o['order_id'], 1, 'short')
    assert srv.toss.pay['pk1']['balanceAmount'] == 200 and [r['payment_status'] for r in H.fact_order_rows(o)] == ['REFUNDED', 'APPROVED']
    srv.cancel_line(o['order_id'], 2, 'short')
    assert o['order_status'] == 'CANCELLED' and o['payment_status'] == 'REFUNDED'


def test_agreement_customer_pays_by_invoice(srv):
    o = srv.create('20270301', 'Sejong', [('PRD-001', 4)], agreement='AGR-000016')
    assert o['order_status'] == 'CONFIRMED' and H.fact_order_rows(o)[0]['payment_method'] == 'INVOICE'


def test_output_fields_exist_in_the_dictionary():
    import json
    c = json.load(open(os.path.join(S.ROOT, 'simulator/saessak_sim/schema.json')))['fact_columns']
    row = S.day_summary([order(1, [BIB])], 's', '2027-03-01')[0][0]
    assert set(row) - {'store_id', 'menu_item_id'} <= set(c['FACT-033'])
    o = H.OrderServer(Toss(), {'PRD-001': 1}, {'a': 'GJ-01'}).create('20270301', 'a', [('PRD-001', 1)])
    assert set(H.fact_order_rows(o)[0]) - {'product_id', 'sales_channel_code', 'location_id', 'agreement_id'} <= set(c['FACT-013'])
