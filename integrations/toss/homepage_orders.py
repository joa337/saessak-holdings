"""Homepage direct supply orders paid through Toss Payments. Reference code of the order server, standard library only.

`toss(method, path, body, headers)` is passed in and must return the Payment object; the secret key stays inside it.
"""
import uuid

STATUS = {'READY': 'READY', 'IN_PROGRESS': 'READY', 'WAITING_FOR_DEPOSIT': 'READY', 'DONE': 'APPROVED', 'PARTIAL_CANCELED': 'APPROVED',
          'CANCELED': 'REFUNDED', 'ABORTED': 'CANCELLED', 'EXPIRED': 'CANCELLED'}  # Toss status -> FACT-013 payment_status


class Refused(Exception):
    pass


class OrderServer:
    def __init__(self, toss, prices, areas):
        self.toss, self.prices, self.areas = toss, prices, areas  # prices: product_id -> price per 5 kg box; areas: delivery area -> hub
        self.orders, self.n = {}, 0

    def create(self, day, area, lines, agreement=None):
        """The browser sends products and boxes only. The amount is always computed here. An agreement customer may pay by invoice."""
        if area not in self.areas:
            raise Refused('AREA_NOT_SERVED')
        if not lines or any(p not in self.prices or type(b) is not int or b < 1 for p, b in lines):
            raise Refused('BAD_LINE')
        self.n += 1
        oid = f'ORD-{day}-{self.n:06d}'
        o = self.orders[oid] = dict(order_id=oid, hub=self.areas[area], agreement=agreement, attempt=0, payment_key=None,
                                    lines=[dict(line_no=i + 1, product_id=p, boxes=b, kg=b * 5, amount=b * self.prices[p], cancelled=False)
                                           for i, (p, b) in enumerate(lines)],
                                    order_status='CONFIRMED' if agreement else 'RECEIVED', payment_status='NOT_REQUIRED' if agreement else 'READY')
        o['amount'] = sum(x['amount'] for x in o['lines'])
        return o

    def start_payment(self, oid):
        """What the payment widget needs. Each try gets its own Toss order number, so a failed try never blocks the next one."""
        o = self.orders[oid]
        if o['payment_status'] in ('APPROVED', 'NOT_REQUIRED', 'REFUNDED'):
            raise Refused('NOTHING_TO_PAY')
        o['attempt'] += 1
        o['idempotency'] = str(uuid.uuid4())
        return dict(orderId=f'{oid}-P{o["attempt"]}', amount=dict(currency='KRW', value=o['amount']))

    def confirm(self, payment_key, toss_order_id, amount):
        """After the browser returns to successUrl. Everything in that address can be edited by the buyer, so it is compared first."""
        o = self._order(toss_order_id)
        if o['payment_status'] == 'APPROVED':
            if o['payment_key'] == payment_key:
                return o  # page reloaded
            raise Refused('ALREADY_PAID')
        if toss_order_id != f'{o["order_id"]}-P{o["attempt"]}' or amount != o['amount']:
            raise Refused('AMOUNT_OR_ORDER_CHANGED')
        p = self.toss('POST', '/v1/payments/confirm', dict(paymentKey=payment_key, orderId=toss_order_id, amount=amount), {'Idempotency-Key': o['idempotency']})
        return self._apply(o, p)

    def webhook(self, event):
        """A payment webhook is only a hint: the state is always read again from Toss, so a forged call changes nothing."""
        if event.get('eventType') != 'PAYMENT_STATUS_CHANGED':
            return None
        p = self.toss('GET', '/v1/payments/' + event['data']['paymentKey'], None, {})
        try:
            return self._apply(self._order(p['orderId']), p)
        except KeyError:
            return None  # not one of our orders

    def cancel_line(self, oid, line_no, reason):
        """Before the cut-off, or when a box could not be delivered: refund exactly that line."""
        o = self.orders[oid]
        x = next(x for x in o['lines'] if x['line_no'] == line_no)
        if x['cancelled']:
            return o
        if o['payment_status'] == 'APPROVED':
            self.refund(oid, x['amount'], reason, f'L{line_no}-cancel')
        x['cancelled'] = True
        if all(y['cancelled'] for y in o['lines']):
            o['order_status'] = 'CANCELLED'
        return o

    def refund(self, oid, amount, reason, key):
        """Refund part or all of a paid order or reservation. The same key never refunds twice."""
        o = self.orders[oid]
        if o['payment_status'] != 'APPROVED' or amount <= 0:
            return o
        p = self.toss('POST', f'/v1/payments/{o["payment_key"]}/cancel', dict(cancelReason=reason, cancelAmount=amount), {'Idempotency-Key': f'{oid}-{key}'})
        return self._apply(o, p)

    def _order(self, toss_order_id):
        return self.orders[toss_order_id.rsplit('-P', 1)[0]]

    def _apply(self, o, p):
        if p['totalAmount'] != o['amount']:
            raise Refused('AMOUNT_OR_ORDER_CHANGED')
        if o['payment_key'] and o['payment_key'] != p['paymentKey']:
            return o  # an older, abandoned try must not overwrite the paid one
        new = STATUS[p['status']]
        if new == 'CANCELLED':
            return o  # this try failed; the order stays open for another try
        o['payment_status'] = new
        if new == 'APPROVED':
            o['payment_key'] = p['paymentKey']
            if o['order_status'] == 'RECEIVED':
                o['order_status'] = 'CONFIRMED'
        if new == 'REFUNDED':
            o['order_status'] = 'CANCELLED'
        return o


def fact_order_rows(o):
    """FACT-013 rows: no buyer name, address or phone."""
    return [dict(order_id=o['order_id'], line_no=x['line_no'], product_id=x['product_id'], sales_channel_code='ONLINE', location_id=o['hub'],
                 agreement_id=o['agreement'], ordered_qty=x['boxes'], unit='box', order_status='CANCELLED' if x['cancelled'] else o['order_status'],
                 payment_method='INVOICE' if o['agreement'] else 'ONLINE', payment_provider=None if o['agreement'] else 'Toss Payments',
                 payment_key=o['payment_key'], payment_status='REFUNDED' if x['cancelled'] and o['payment_key'] else o['payment_status']) for x in o['lines']]
