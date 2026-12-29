import json
import os
from datetime import datetime, timedelta

import pytest

import homepage_orders as H
import reservations as R
import store_sales as S
from test_toss import Toss

VISIT = datetime(2029, 3, 10, 18)
ITEM = 'MN-BF-VEGAN'


@pytest.fixture
def desk():
    return R.ReservationDesk(H.OrderServer(Toss(), {}, {}), {ITEM: 100}, {('B1', VISIT): 10, ('P1', VISIT): 6}, {VISIT.date(): ITEM})  # made-up price and seats


def paid(desk, covers, days=20):
    now = VISIT - timedelta(days=days)
    r = desk.reserve('BUFFET', 'B1', VISIT, covers, now, ITEM); w = desk.orders.start_payment(r['id'])
    return desk.confirm(r['id'], 'pk' + r['id'], w['orderId'], w['amount']['value'], now)


def test_buffet_is_booked_only_after_full_payment(desk):
    now = VISIT - timedelta(days=20)
    r = desk.reserve('BUFFET', 'B1', VISIT, 8, now, ITEM)
    assert r['status'] == 'HELD' and desk.fact_rows() == []
    with pytest.raises(H.Refused):
        desk.reserve('BUFFET', 'B1', VISIT, 3, now, ITEM)
    assert desk.free('B1', VISIT, now + R.HOLD) == 10  # an unpaid hold ends
    desk.cancel(r['id'], now)
    assert paid(desk, 8)['status'] == 'BOOKED'


def test_late_payment_after_seats_are_gone_is_refused_before_money_moves(desk):
    now = VISIT - timedelta(days=20)
    r = desk.reserve('BUFFET', 'B1', VISIT, 8, now, ITEM); w = desk.orders.start_payment(r['id'])
    late = now + R.HOLD
    q = desk.reserve('BUFFET', 'B1', VISIT, 8, late, ITEM); v = desk.orders.start_payment(q['id']); desk.confirm(q['id'], 'q', v['orderId'], 800, late)
    with pytest.raises(H.Refused):
        desk.confirm(r['id'], 'r', w['orderId'], 800, late)
    assert desk.orders.toss.calls == 1


@pytest.mark.parametrize('days,refund', [(20, 500), (7, 500), (6, 300), (0, 300)])
def test_cancel_refund(desk, days, refund):
    r = paid(desk, 5)
    desk.cancel(r['id'], VISIT - timedelta(days=days, hours=1)); desk.cancel(r['id'], VISIT - timedelta(hours=1))
    assert r['refund'] == refund and desk.orders.toss.pay['pk' + r['id']]['balanceAmount'] == 500 - refund


def test_cancelled_hold_cannot_be_paid(desk):
    now = VISIT - timedelta(days=20)
    r = desk.reserve('BUFFET', 'B1', VISIT, 2, now, ITEM); w = desk.orders.start_payment(r['id']); desk.cancel(r['id'], now)
    with pytest.raises(H.Refused):
        desk.confirm(r['id'], 'x', w['orderId'], 200, now)
    assert desk.orders.toss.calls == 0


def test_visit_no_show_and_store_day(desk):
    a, b = paid(desk, 4), paid(desk, 2)
    desk.arrive(a['id'], 3, VISIT); desk.close_day(VISIT.date())
    assert b['status'] == 'NO_SHOW' and b['refund'] == 120
    rows = desk.pos_rows('B1', VISIT.date())
    assert len(rows) == 1 and rows[0]['items_sold'] == 3 and rows[0]['order_channel'] == 'RESERVATION'
    assert sum(S.microgreens_kg(rows).values()) == pytest.approx(3 * 0.12)  # PLACEHOLDER recipe
    with pytest.raises(H.Refused):
        desk.arrive(b['id'], 2, VISIT)


def test_premium_pays_at_the_till_so_no_row_is_added(desk):
    r = desk.reserve('PREMIUM', 'P1', VISIT, 4, VISIT - timedelta(days=1)); desk.arrive(r['id'], 4, VISIT, 'A-001')
    assert r['amount'] == 0 and desk.pos_rows('P1', VISIT.date()) == [] and desk.fact_rows()[0]['till_order_no'] == 'A-001'


def test_refused(desk):
    now = VISIT - timedelta(days=1)
    for a in [('BUFFET', 'B1', VISIT, 2, now, 'MN-BF-HANWOO'), ('BUFFET', 'B1', VISIT, 2, now), ('PREMIUM', 'P1', VISIT, 0, now), ('PREMIUM', 'P1', VISIT, 7, now), ('PREMIUM', 'P1', VISIT, 1, VISIT)]:
        with pytest.raises(H.Refused):
            desk.reserve(*a)


def test_expected_covers():
    assert R.expected_covers(60, 20, 50, 0.9, True) == pytest.approx(81)  # 50 booked + 40 still to come
    assert R.expected_covers(100, 10, 30, 0.9, False) == pytest.approx(118)  # 20 more than usual at this point
    assert R.expected_covers(100, 10, 10, 0.9, False) == 100  # a usual day changes nothing


def test_fields_exist_in_the_dictionary(desk):
    paid(desk, 2)
    c = json.load(open(os.path.join(S.ROOT, 'simulator/saessak_sim/schema.json')))['fact_columns']['FACT-041']
    assert set(desk.fact_rows()[0]) - {'store_id', 'menu_item_id'} <= set(c)
    assert not {x for x in c if 'name' in x or 'phone' in x}
