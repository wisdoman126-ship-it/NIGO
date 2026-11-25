from sqlalchemy import func, select

from pkg.models import CartReservation, Product, db


def available_quantities(products):
    product_ids = [product.product_id for product in products]
    if not product_ids:
        return {}

    reserved_rows = (
        db.session.query(
            CartReservation.product_id,
            func.sum(CartReservation.quantity),
        )
        .filter(CartReservation.product_id.in_(product_ids))
        .group_by(CartReservation.product_id)
        .all()
    )
    reserved_by_product = {
        product_id: quantity for product_id, quantity in reserved_rows
    }
    return {
        product.product_id: max(
            product.quantity - reserved_by_product.get(product.product_id, 0),
            0,
        )
        for product in products
    }


def reserve_one_unit(customer_id, product_id):
    product = db.session.scalar(
        select(Product)
        .where(Product.product_id == product_id)
        .with_for_update()
    )
    if (
        product is None
        or product.status != "available"
        or not product.farmer.is_active
        or product.quantity <= 0
    ):
        return False

    reserved_quantity = (
        db.session.query(func.coalesce(func.sum(CartReservation.quantity), 0))
        .filter(CartReservation.product_id == product_id)
        .scalar()
    )
    if product.quantity - reserved_quantity < 1:
        return False

    reservation = (
        db.session.query(CartReservation)
        .filter_by(
            customer_id=customer_id,
            product_id=product_id,
            order_id=None,
        )
        .with_for_update()
        .first()
    )
    if reservation is None:
        reservation = CartReservation(
            customer_id=customer_id,
            product_id=product_id,
            quantity=1,
        )
        db.session.add(reservation)
    else:
        reservation.quantity += 1
    return True


def settle_order_inventory(order):
    ordered_quantities = {}
    for item in order.items:
        ordered_quantities[item.product_id] = (
            ordered_quantities.get(item.product_id, 0) + item.quantity
        )

    reservations = (
        CartReservation.query.filter_by(order_id=order.order_id)
        .with_for_update()
        .all()
    )
    if reservations:
        reserved_quantities = {
            reservation.product_id: reservation.quantity
            for reservation in reservations
        }
        if reserved_quantities != ordered_quantities:
            raise ValueError("Order inventory reservations do not match its items.")
    else:
        other_reservations = (
            db.session.query(
                CartReservation.product_id,
                func.sum(CartReservation.quantity),
            )
            .filter(CartReservation.product_id.in_(ordered_quantities))
            .group_by(CartReservation.product_id)
            .all()
        )
        reserved_by_product = {
            product_id: quantity for product_id, quantity in other_reservations
        }
        for product_id, quantity in ordered_quantities.items():
            product = db.session.scalar(
                select(Product)
                .where(Product.product_id == product_id)
                .with_for_update()
            )
            if (
                product is None
                or product.quantity - reserved_by_product.get(product_id, 0) < quantity
            ):
                raise ValueError(
                    "There is not enough unreserved stock to confirm this payment."
                )

    products = {}
    for product_id, quantity in ordered_quantities.items():
        product = db.session.scalar(
            select(Product)
            .where(Product.product_id == product_id)
            .with_for_update()
        )
        if product is None or product.quantity < quantity:
            raise ValueError("There is not enough stock to confirm this payment.")
        products[product_id] = product

    for product_id, quantity in ordered_quantities.items():
        product = products[product_id]
        product.quantity -= quantity
        if product.quantity == 0:
            product.status = "out_of_stock"

    for reservation in reservations:
        db.session.delete(reservation)
