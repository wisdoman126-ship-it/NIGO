from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from pkg.models import Payout


COMMISSION_RATE = Decimal("0.05")
CENT = Decimal("0.01")


def _build_payout(order, gross_amount, **recipient):
    gross_amount = Decimal(gross_amount).quantize(CENT, rounding=ROUND_HALF_UP)
    commission = (gross_amount * COMMISSION_RATE).quantize(
        CENT,
        rounding=ROUND_HALF_UP,
    )
    return Payout(
        order=order,
        gross_amount=gross_amount,
        commission_amount=commission,
        net_amount=gross_amount - commission,
        **recipient,
    )


def create_farmer_payouts(order):
    totals_by_farmer = defaultdict(lambda: Decimal("0.00"))
    for item in order.items:
        totals_by_farmer[item.product.farmer_id] += Decimal(item.subtotal)

    existing_farmer_ids = {
        payout.farmer_id
        for payout in order.payouts
        if payout.farmer_id is not None
    }
    return [
        _build_payout(order, gross_amount, farmer_id=farmer_id)
        for farmer_id, gross_amount in totals_by_farmer.items()
        if farmer_id not in existing_farmer_ids
    ]


def create_transporter_payout(order, transporter_id):
    if order.delivery_fee <= 0:
        return None
    if any(payout.transporter_id == transporter_id for payout in order.payouts):
        return None
    return _build_payout(
        order,
        order.delivery_fee,
        transporter_id=transporter_id,
    )
