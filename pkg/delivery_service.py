from pkg.models import DeliveryConfirmation, OrderItem, Product


def required_farmer_ids(order):
    return {
        farmer_id
        for (farmer_id,) in (
            OrderItem.query.join(OrderItem.product)
            .filter(OrderItem.order_id == order.order_id)
            .with_entities(Product.farmer_id)
            .distinct()
            .all()
        )
    }


def has_confirmation(order, confirmer_type, confirmer_id):
    return any(
        confirmation.confirmer_type == confirmer_type
        and confirmation.confirmer_id == confirmer_id
        for confirmation in order.delivery_confirmations
    )


def farmers_have_handed_off(order):
    confirmed_actors = {
        (confirmation.confirmer_type, confirmation.confirmer_id)
        for confirmation in order.delivery_confirmations
    }
    return all(
        ("farmer", farmer_id) in confirmed_actors
        for farmer_id in required_farmer_ids(order)
    )


def finalize_if_fully_confirmed(order):
    confirmed_actors = {
        (confirmation.confirmer_type, confirmation.confirmer_id)
        for confirmation in order.delivery_confirmations
    }
    farmers_confirmed = farmers_have_handed_off(order)
    if (
        ("transporter", order.transporter_id) in confirmed_actors
        and ("customer", order.customer_id) in confirmed_actors
        and farmers_confirmed
    ):
        order.status = "delivered"
        return True
    return False


def add_confirmation(order, confirmer_type, confirmer_id):
    if has_confirmation(order, confirmer_type, confirmer_id):
        return False
    order.delivery_confirmations.append(
        DeliveryConfirmation(
            confirmer_type=confirmer_type,
            confirmer_id=confirmer_id,
        )
    )
    finalize_if_fully_confirmed(order)
    return True
