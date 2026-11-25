from flask import current_app, render_template,request,redirect,flash,url_for,session,make_response
from werkzeug.security import generate_password_hash,check_password_hash
from pkg import app
from pkg.models import (
    db,
    CartReservation,
    Customer,
    CustomerOrder,
    Farmer,
    OrderItem,
    Payment,
    Product,
)
from sqlalchemy import func, text,select
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal, ROUND_HALF_UP
from flask_mail import Message
from pkg import mail
from pkg.payment_service import PaystackError, initialize_transaction, verify_transaction
from pkg.payout_service import create_farmer_payouts
from pkg.delivery_service import add_confirmation, has_confirmation
from pkg.delivery_service import farmers_have_handed_off
from pkg.inventory_service import (
    available_quantities,
    reserve_one_unit,
    settle_order_inventory,
)
from uuid import uuid4



@app.route("/")
def homepage():
    return render_template("homepage.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/register",methods=["GET","POST"])
def register_customer():
    if request.method == "POST":
        cust_fname = request.form.get("custfirstname", "").strip()
        cust_lname = request.form.get("custlastname", "").strip()
        cust_uname = request.form.get("custusername", "").strip()
        cust_email = request.form.get("custemail", "").strip()
        cust_address = request.form.get("custaddress", "").strip()
        cust_phone = request.form.get("custphone", "").strip()
        password_hash = request.form.get("custpassword")
        confirm_password = request.form.get("confirm_password")

        if (
            not cust_fname
            or not cust_lname
            or not cust_email
            or not cust_address
            or not cust_uname
            or not cust_phone
            or not password_hash
            or not confirm_password
        ):
            flash("Please fill in all required fields.", "error")
            return render_template("register.html")
        if len(password_hash) < 7:
            flash("Password must be at least 7 characters long.", "error")
            return render_template("register.html")
        if password_hash != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")
        try:
            validate_email(cust_email)
        except EmailNotValidError:
            flash("Invalid email address.", "error")
            return render_template("register.html")
        existing_customer = Customer.query.filter_by(cust_email=cust_email).first()
        if existing_customer:
            flash("Email address already exists.", "error")
            return render_template("register.html")
        try:
            new_customer = Customer(
                cust_fname=cust_fname,
                cust_lname=cust_lname,
                cust_email=cust_email,
                cust_uname=cust_uname,
                cust_address=cust_address,
                password_hash=generate_password_hash(password_hash),
                cust_phone=cust_phone
            )
            db.session.add(new_customer)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("Could not register customer.")
            flash("An error occurred while registering. Please try again.", "error")
            return render_template("register.html", message="An error occurred while registering. Please try again.")

        try:
            msg = Message(
                subject="Welcome to NIGO! 🌱",
                recipients=[new_customer.cust_email],
            )
            msg.body = f"""
            Dear {new_customer.cust_fname},

            Welcome to NIGO! 🌱

            Thank you for joining NIGO, your digital agriculture
            marketplace connecting Nigerian farmers, customers,
            and transporters on one platform.

            We are delighted to have you as part of our community.

            Thank you for choosing NIGO. We wish you a rewarding
            experience with us!

            Warm regards,

            The NIGO Team
            """
            mail.send(msg)
            flash("Registration successful! A welcome email has been sent.", "success")
        except Exception:
            current_app.logger.exception(
                "Customer %s registered, but the welcome email could not be sent.",
                new_customer.cust_id,
            )
            flash(
                "Registration successful, but we could not send your welcome email.",
                "warning",
            )
        return redirect(url_for("login_customer"))
    return render_template("register.html")           
                    
       
        
        
    
    


@app.route("/login",methods=["GET","POST"])
def login_customer():
    if request.method == "POST":
        cust_email = request.form.get("email")
        password_hash = request.form.get("password")
        if not cust_email and not password_hash:
            flash("Please enter your email and password.", "error")
            return render_template("login.html")
        try:
            
            if cust_email != None and password_hash != None:
                customer = Customer.query.filter_by(cust_email=cust_email).first()
                
                if customer and check_password_hash(customer.password_hash,password_hash):
                    session["onlinecustomer"] = customer.cust_id
                    flash(f"login sucessfullly,{customer.cust_uname}")
                    return redirect(url_for("customer_dashboard"))
                else:
                    flash("invalid email or password")
                    
            else:
                
                return redirect(url_for("login_customer"))
        except SQLAlchemyError:
            flash("server is down refresh and try again")  
            return render_template("login.html")         
                
            
            
        
    return render_template("login.html")




@app.route("/customer/dashboard")
def customer_dashboard():

    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    cust_id = session["onlinecustomer"]

    customer = Customer.query.get(cust_id)
    if customer is None:
        session.pop("onlinecustomer", None)
        return redirect(url_for("login_customer"))
    products = Product.query.filter_by(status="available").join(Product.farmer).filter(
        Farmer.is_active.is_(True)
    ).all()

    response= make_response(
        render_template(
        "customers_dashboard.html",
        customer=customer,
        products=products,
        available_quantities=available_quantities(products),
    ))
    
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response
    
    
@app.route('/logout/',methods=["GET","POST"])
def logout():
    session.pop("onlinecustomer", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("login_customer"))

@app.route("/customer/cart/add/<int:product_id>", methods=["POST"])
def add_cart(product_id):

    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    customer = db.session.get(Customer, session["onlinecustomer"])
    if customer is None:
        session.pop("onlinecustomer", None)
        return redirect(url_for("login_customer"))

    try:
        if not reserve_one_unit(customer.cust_id, product_id):
            db.session.rollback()
            flash("This product is out of stock or all remaining units are reserved.")
            return redirect(url_for("customer_dashboard"))
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception(
            "Customer %s could not reserve product %s.",
            customer.cust_id,
            product_id,
        )
        flash("We could not add this product to your cart. Please try again.")
        return redirect(url_for("customer_dashboard"))

    flash("Product added to your cart!")
    return redirect(url_for("customer_dashboard"))


@app.route("/customer/cart/remove/<int:product_id>", methods=["POST"])
def remove_cart_item(product_id):
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    reservation = CartReservation.query.filter_by(
        customer_id=session["onlinecustomer"],
        product_id=product_id,
        order_id=None,
    ).with_for_update().first()
    if reservation is None:
        flash("That product is not in your cart.")
        return redirect(url_for("mycart"))

    db.session.delete(reservation)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception(
            "Customer %s could not remove product %s from cart.",
            session["onlinecustomer"],
            product_id,
        )
        flash("We could not remove that item. Please try again.")
        return redirect(url_for("mycart"))

    flash("Product removed from your cart.")
    return redirect(url_for("mycart"))


@app.route("/customer/cart/clear", methods=["POST"])
def clear_cart():
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    try:
        CartReservation.query.filter_by(
            customer_id=session["onlinecustomer"],
            order_id=None,
        ).delete(synchronize_session=False)
        session.pop("cart", None)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception(
            "Customer %s could not clear their cart.",
            session["onlinecustomer"],
        )
        flash("We could not clear your cart. Please try again.")
        return redirect(url_for("mycart"))

    flash("Your cart has been cleared.")
    return redirect(url_for("mycart"))


@app.route("/mycart")
def mycart():

    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    cart_products = []
    cart_total = Decimal("0.00")
    reservations = CartReservation.query.filter_by(
        customer_id=session["onlinecustomer"],
        order_id=None,
    ).all()
    for reservation in reservations:
        product = db.session.get(Product, reservation.product_id)
        if product is None:
            continue
        subtotal = Decimal(product.price) * reservation.quantity
        cart_products.append(
            {
                "product": product,
                "quantity": reservation.quantity,
                "subtotal": subtotal,
            }
        )
        cart_total += subtotal

    return render_template(
        "customer_cart.html",
        cart_products=cart_products,
        cart_total=cart_total
    )


@app.route("/customer/checkout", methods=["POST"])
def checkout():
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    customer = db.session.get(Customer, session["onlinecustomer"])
    if customer is None:
        session.pop("onlinecustomer", None)
        return redirect(url_for("login_customer"))

    reservations = (
        CartReservation.query.filter_by(
            customer_id=customer.cust_id,
            order_id=None,
        )
        .with_for_update()
        .all()
    )
    if not reservations:
        flash("Your cart is empty.")
        return redirect(url_for("mycart"))

    order_items = []
    cart_total = Decimal("0.00")
    try:
        reserved_by_product = {}
        for reservation in reservations:
            quantity = reservation.quantity
            product = db.session.get(Product, reservation.product_id)
            if quantity < 1 or product is None:
                raise ValueError
            reserved_by_product[product.product_id] = (
                reserved_by_product.get(product.product_id, 0) + quantity
            )
            if (
                product.status != "available"
                or not product.farmer.is_active
                or quantity > product.quantity
            ):
                flash(f"{product.product_name} is no longer available in that quantity.")
                return redirect(url_for("mycart"))

            unit_price = Decimal(product.price)
            subtotal = unit_price * quantity
            cart_total += subtotal
            order_items.append(
                OrderItem(
                    product=product,
                    quantity=quantity,
                    unit_price=unit_price,
                    subtotal=subtotal,
                )
            )
        for product_id, reserved_quantity in reserved_by_product.items():
            total_reserved = (
                db.session.query(func.coalesce(func.sum(CartReservation.quantity), 0))
                .filter(CartReservation.product_id == product_id)
                .scalar()
            )
            product = db.session.get(Product, product_id)
            if product is None or total_reserved > product.quantity:
                flash("Some cart quantities are no longer available. Review your cart.")
                return redirect(url_for("mycart"))
    except (TypeError, ValueError, OverflowError):
        flash("Your cart contains an invalid item. Please review it and try again.")
        return redirect(url_for("mycart"))

    delivery_address = request.form.get("delivery_address", "").strip()
    if not delivery_address or len(delivery_address) > 255:
        flash("Enter a delivery location of 255 characters or fewer.")
        return redirect(url_for("mycart"))

    order = CustomerOrder(
        customer=customer,
        delivery_address=delivery_address,
        total_amount=cart_total,
        items=order_items,
    )
    db.session.add(order)
    try:
        db.session.flush()
        for reservation in reservations:
            reservation.order_id = order.order_id
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save the customer order.")
        flash("We could not save your order. Please try again.")
        return redirect(url_for("mycart"))

    session.pop("cart", None)
    flash("Order submitted. You can pay after the admin quotes the delivery fee.", "success")
    return redirect(url_for("customer_orders"))


@app.route("/customer/orders")
def customer_orders():
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    customer = db.session.get(Customer, session["onlinecustomer"])
    if customer is None:
        session.pop("onlinecustomer", None)
        return redirect(url_for("login_customer"))

    orders = CustomerOrder.query.filter_by(customer_id=customer.cust_id).order_by(
        CustomerOrder.order_date.desc()
    ).all()
    return render_template("customer_orders.html", customer=customer, orders=orders)


@app.route("/customer/orders/<int:order_id>/confirm-received", methods=["POST"])
def confirm_order_received(order_id):
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    customer = db.session.get(Customer, session["onlinecustomer"])
    order = db.session.get(CustomerOrder, order_id)
    if (
        customer is None
        or order is None
        or order.customer_id != customer.cust_id
        or order.transporter_id is None
        or order.status not in ("processing", "delivered")
        or not any(payment.status == "successful" for payment in order.payments)
        or not farmers_have_handed_off(order)
        or not has_confirmation(order, "transporter", order.transporter_id)
    ):
        flash("This order is not ready for customer receipt confirmation.")
        return redirect(url_for("customer_orders"))
    if has_confirmation(order, "customer", customer.cust_id):
        flash("You have already confirmed receipt of this order.")
        return redirect(url_for("customer_orders"))

    add_confirmation(order, "customer", customer.cust_id)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save customer delivery confirmation.")
        flash("We could not save your receipt confirmation. Please try again.")
        return redirect(url_for("customer_orders"))
    app.logger.info(
        "Customer %s confirmed receipt of order %s.",
        customer.cust_id,
        order.order_id,
    )
    if order.status == "delivered":
        flash("Receipt confirmed. All required parties have confirmed delivery.", "success")
    else:
        flash("Receipt confirmed and reported to the admin. Farmer confirmations are still required.")
    return redirect(url_for("customer_orders"))


@app.route("/customer/orders/<int:order_id>/pay", methods=["POST"])
def pay_for_order(order_id):
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    order = db.session.get(CustomerOrder, order_id)
    if order is None or order.customer_id != session["onlinecustomer"]:
        flash("Order not found.")
        return redirect(url_for("customer_orders"))
    if not order.delivery_fee_quoted or order.status != "pending":
        flash("This order is not ready for payment.")
        return redirect(url_for("customer_orders"))
    if any(payment.status == "successful" for payment in order.payments):
        flash("This order has already been paid.")
        return redirect(url_for("customer_orders"))
    if any(payment.status == "pending" for payment in order.payments):
        flash("A payment attempt is already in progress. Please verify it before retrying.")
        return redirect(url_for("customer_orders"))

    amount = Decimal(order.total_amount) + Decimal(order.delivery_fee)
    amount_kobo = int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    if amount_kobo <= 0:
        flash("The order total must be greater than zero.")
        return redirect(url_for("customer_orders"))

    customer = db.session.get(Customer, order.customer_id)
    payment = Payment(
        reference=f"NIGO-{uuid4().hex}",
        amount_kobo=amount_kobo,
        currency="NGN",
        status="pending",
        order=order,
    )
    db.session.add(payment)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save the Paystack payment attempt.")
        flash("We could not start payment. Please try again.")
        return redirect(url_for("customer_orders"))

    try:
        authorization_url = initialize_transaction(
            payment,
            customer.cust_email,
            url_for("payment_callback", _external=True),
        )
    except PaystackError as exc:
        payment.status = "failed"
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Could not save failed Paystack payment status.")
        app.logger.warning("Paystack initialization failed: %s", exc)
        flash(str(exc))
        return redirect(url_for("customer_orders"))

    return redirect(authorization_url)


def _confirm_payment(payment):
    if payment.status == "successful":
        return
    settle_order_inventory(payment.order)
    payment.status = "successful"
    payment.order.status = "confirmed"
    for payout in create_farmer_payouts(payment.order):
        db.session.add(payout)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save verified Paystack payment.")
        raise


@app.route("/customer/payment/callback")
def payment_callback():
    if "onlinecustomer" not in session:
        return redirect(url_for("login_customer"))

    reference = request.args.get("reference") or request.args.get("trxref")
    payment = Payment.query.filter_by(reference=reference).first() if reference else None
    if payment is None or payment.order.customer_id != session["onlinecustomer"]:
        flash("Payment record not found.")
        return redirect(url_for("customer_orders"))

    try:
        if verify_transaction(payment):
            _confirm_payment(payment)
            ordered_cart = {
                str(item.product_id): item.quantity for item in payment.order.items
            }
            if session.get("cart") == ordered_cart:
                session.pop("cart", None)
            flash("Payment confirmed. Your order and farmer payout balances are recorded.", "success")
        else:
            payment.status = "failed"
            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                app.logger.exception("Could not save failed payment status.")
                flash("We could not update your payment status. Please try again.")
                return redirect(url_for("customer_orders"))
            flash("Paystack reports that this payment was not completed.")
    except PaystackError as exc:
        app.logger.warning("Paystack callback verification failed: %s", exc)
        flash(str(exc))
    except ValueError:
        db.session.rollback()
        app.logger.exception(
            "Verified payment could not be reconciled with inventory for order %s.",
            payment.order_id,
        )
        flash(
            "Payment was received, but inventory could not be reconciled. Please contact support.",
            "error",
        )
    except SQLAlchemyError:
        db.session.rollback()
        flash("Payment was verified, but we could not update your order. Please contact support.")
    return redirect(url_for("customer_orders"))
