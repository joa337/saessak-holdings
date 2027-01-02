"""Premium store and buffet reservations. Reference code, standard library only; part of the order server.

Buffet: paid in full in advance through Toss Payments. Premium store: seats only, paid at the till.
All policy numbers marked PLACEHOLDER are proposals. No screen, no buyer details: only the number of guests is handled here.
"""
from datetime import timedelta

from homepage_orders import Refused

FREE_CANCEL_DAYS = 7  # decided by the founder (2026-11-16) for the buffet
KEEP_SHARE_PCT = 40  # PLACEHOLDER: share kept after the free period or for a no-show; the consumer guideline allows up to 40%
HOLD = timedelta(minutes=10)  # PLACEHOLDER: seats kept while the guest pays


class ReservationDesk:
    def __init__(self, orders, menu, seats, rotation):
        """menu: item -> price per guest; seats: (store, visit time) -> guests that fit; rotation: visit date -> buffet special of that day."""
        self.orders, self.menu, self.seats, self.rotation = orders, menu, seats, rotation
        self.book, self.n = {}, 0

    def free(self, store, visit, now):
        used = sum(r['covers'] for r in self.book.values() if (r['store'], r['visit']) == (store, visit)
                   and (r['status'] in ('BOOKED', 'ARRIVED', 'NO_SHOW') or r['status'] == 'HELD' and now < r['held_until']))
        return self.seats.get((store, visit), 0) - used

    def reserve(self, kind, store, visit, covers, now, item=None):
        if type(covers) is not int or covers < 1 or visit <= now or kind not in ('BUFFET', 'PREMIUM'):
            raise Refused('BAD_RESERVATION')
        if kind == 'BUFFET' and (item is None or item != self.rotation.get(visit.date())):
            raise Refused('NOT_ON_THE_ROTATION')  # the company sets the rotation; guests choose a day that fits
        if covers > self.free(store, visit, now):
            raise Refused('FULL')
        self.n += 1
        rid = f'RSV-{visit:%Y%m%d}-{self.n:06d}'
        prepaid = kind == 'BUFFET'
        r = self.book[rid] = dict(id=rid, kind=kind, store=store, visit=visit, covers=covers, item=item, status='HELD' if prepaid else 'BOOKED',
                                  held_until=now + HOLD, booked=None if prepaid else now, cancelled=None, arrived=None, came=None, refund=0, till_order=None,
                                  amount=covers * self.menu[item] if prepaid else 0)
        if prepaid:  # payment uses the same steps as a homepage order
            self.orders.orders[rid] = dict(order_id=rid, amount=r['amount'], attempt=0, payment_key=None, payment_status='READY', order_status='RECEIVED', lines=[])
        return r

    def confirm(self, rid, payment_key, toss_order_id, amount, now):
        r = self.book[rid]
        if r['status'] not in ('HELD', 'BOOKED'):
            raise Refused('NOTHING_TO_PAY')  # cancelled in the meantime
        if r['status'] == 'HELD' and now >= r['held_until'] and r['covers'] > self.free(r['store'], r['visit'], now):
            raise Refused('FULL')  # the seats went to someone else; refused before any money moves
        if not toss_order_id.startswith(rid + '-P'):
            raise Refused('AMOUNT_OR_ORDER_CHANGED')
        self.orders.confirm(payment_key, toss_order_id, amount)
        return self.sync(rid, now)

    def sync(self, rid, now):
        """Also called after a payment event, when the browser closed before the answer arrived."""
        r = self.book[rid]
        if r['status'] == 'HELD' and self.orders.orders[rid]['payment_status'] == 'APPROVED':
            r.update(status='BOOKED', booked=now)
        return r

    def cancel(self, rid, now):
        r = self.book[rid]
        if r['status'] == 'BOOKED':
            days = (r['visit'].date() - now.date()).days
            r.update(status='CANCELLED', cancelled=now)
            self._refund(r, r['amount'] if days >= FREE_CANCEL_DAYS else r['amount'] * (100 - KEEP_SHARE_PCT) // 100)
        elif r['status'] == 'HELD':
            r.update(status='CANCELLED', cancelled=now)
        return r

    def arrive(self, rid, came, now, till_order=None):
        """Staff mark the visit in the staff portal; for a premium store they can add the till order number."""
        r = self.book[rid]
        if r['status'] != 'BOOKED' or came < 1:
            raise Refused('NOT_BOOKED')
        r.update(status='ARRIVED', came=came, arrived=now, till_order=till_order)
        return r

    def close_day(self, day):
        """After closing: whoever did not come is a no-show."""
        for r in self.book.values():
            if r['status'] == 'BOOKED' and r['visit'].date() == day:
                r.update(status='NO_SHOW', came=0)
                self._refund(r, r['amount'] * (100 - KEEP_SHARE_PCT) // 100)

    def _refund(self, r, amount):
        if amount:
            self.orders.refund(r['id'], amount, 'reservation', 'refund')
        r['refund'] = amount

    def pos_rows(self, store, day):
        """FACT-033 rows for prepaid visits, written once on the visit day. The buffet cover is not rung up at the till.

        The guests who came are the units sold, so the recipe gives the food really served. Money of guests who did not come
        is not a menu sale: it stays on FACT-041 and in finance.
        """
        out = {}
        for r in self.book.values():
            if r['kind'] == 'BUFFET' and r['status'] == 'ARRIVED' and r['store'] == store and r['visit'].date() == day:
                part = 'DINNER' if r['visit'].hour >= 17 else 'LUNCH'  # PLACEHOLDER hours, as in store_sales.py
                x = out.setdefault((r['item'], part), dict(store_id=store, date_key=int(f'{day:%Y%m%d}'), menu_item_id=r['item'], day_part=part, order_channel='RESERVATION',
                                                           payment_type='PREPAID', receipts=0, items_sold=0, gross_amount_local=0, discount_local=0, net_amount_local=0))
                gross = r['came'] * self.menu[r['item']]
                x['receipts'] += 1
                x['items_sold'] += r['came']
                x['gross_amount_local'] += gross
                x['net_amount_local'] += gross
        return list(out.values())

    def fact_rows(self):
        """FACT-041 rows: number of guests only, no name or phone."""
        t = lambda d: d.isoformat() if d else None
        return [dict(date_key=int(f'{r["visit"]:%Y%m%d}'), reservation_id=r['id'], line_no=1, store_id=r['store'], menu_item_id=r['item'], reservation_type=r['kind'],
                     booking_channel='HOMEPAGE', visit_ts=t(r['visit']), booked_ts=t(r['booked']), cancelled_ts=t(r['cancelled']), arrived_ts=t(r['arrived']),
                     reservation_status=r['status'], covers_booked=r['covers'], covers_arrived=r['came'], prepaid_amount_local=r['amount'], refund_amount_local=r['refund'],
                     payment_status=self.orders.orders[r['id']]['payment_status'] if r['kind'] == 'BUFFET' else 'NOT_REQUIRED', till_order_no=r['till_order'])
                for r in self.book.values() if r['booked']]


def expected_covers(usual_final, usual_booked_by_now, booked_now, show_share, prepaid):
    """Guests to plan food for on one future day.

    Buffet: reservations are the only way in, so what is booked plus what usually still comes in.
    Premium store: walk-in guests are already in the sales forecast, so only the difference from the usual bookings is added.
    """
    if prepaid:
        return max(0, booked_now + max(0, usual_final - usual_booked_by_now)) * show_share
    return max(0, usual_final + (booked_now - usual_booked_by_now) * show_share)
