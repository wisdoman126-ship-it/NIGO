from flask import  render_template,request,redirect,flash,url_for,session,make_response
from werkzeug.security import generate_password_hash,check_password_hash
from pkg import app
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pkg.models import (
    db,
    Admin,
    BankAccount,
    Customer,
    Farmer,
    Payment,
    Payout,
    Product,
    Transporter,
    CustomerOrder,
)
from sqlalchemy import text,select
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import SQLAlchemyError
from pkg.payment_service import PaystackError, verify_transaction
from pkg.payout_service import create_farmer_payouts
from pkg.delivery_service import required_farmer_ids
from pkg.inventory_service import available_quantities, settle_order_inventory

@app.route("/admin")
def register_admin():
    inp_fname =input("your first name")
    inp_lname = input("your last name")
    inp_username = input("your username")
    inp_email = input("your email")
    inp_password = input("your pass word")
    password_hash = generate_password_hash(inp_password)
    admin= Admin(admin_fname=inp_fname,admin_lname=inp_lname,admin_username=inp_username,admin_email=inp_email,password_hash=password_hash)
    db.session.add(admin)
    db.session.commit()
    return "admin addded succesfully"


@app.route("/admin/login", methods=["GET","POST"])
def login_admin():
    if request.method == "POST":
        inp_email = request.form.get("admin_email")
        inp_pass = request.form.get("admin_password")
        try:
            
    
            if inp_email != None and inp_pass != None:
                admin = Admin.query.filter_by(admin_email=inp_email).first()
                if admin and check_password_hash(admin.password_hash,inp_pass):
                    session["onlineadmin"] = admin.admin_id
                    flash(f"login successfully,{admin.admin_username}")
                    return redirect(url_for("admin_dashboard"))
                else:
                    flash("inavalid credential")
                    return render_template("admin_login.html")
        except SQLAlchemyError:
            flash("there is an issue with the server refresh and try again")
            return render_template("admin_login.html")
    return render_template("admin_login.html")



@app.route("/admin/dashboard")
def admin_dashboard():
    if "onlineadmin" not in session:
        flash("please login first")
        return redirect(url_for("login_admin"))
    admin_id = session["onlineadmin"]
    admin = Admin.query.get(admin_id)
    if admin is None:
        session.pop("onlineadmin",None)
        return render_template("admin_login.html")
     # Get real counts from the database
    total_farmers = Farmer.query.filter_by(is_active=True).count()
    total_customers = Customer.query.count()
    total_transporters = Transporter.query.filter_by(is_active=True).count()
    total_products = Product.query.filter_by(status="available").count()
    orders = CustomerOrder.query.order_by(CustomerOrder.order_date.desc()).all()
        
    response = make_response( render_template("admin_dashboard.html",admin=admin,
                                               total_farmers=total_farmers,
        total_customers=total_customers,
        total_transporters=total_transporters,
        total_products=total_products,
        orders=orders))
    response.headers["Cache-Control"]= "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response


@app.route("/admin/logout",methods=["GET","POST"])
def logout_admin():
    session.pop("onlineadmin",None)
    flash("you have being logout")
    return redirect(url_for("login_admin"))





@app.route("/admin/farmers")
def admin_farmers():
    if "onlineadmin" not in session:
        flash("Please login first")
        return redirect(url_for("login_admin"))

    admin = db.session.get(Admin, session["onlineadmin"])

    if admin is None:
        session.pop("onlineadmin", None)
        flash("Please login again")
        return redirect(url_for("login_admin"))

    farmers = Farmer.query.filter_by(is_active=True).order_by(Farmer.fam_fname).all()

    return render_template(
        "admin_farmers.html",
        admin=admin,
        farmers=farmers
    )

@app.route("/admin/customers")
def admin_customers():
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))

    customers = Customer.query.all()

    return render_template(
        "admin_customers.html",
        customers=customers
    )


@app.route("/admin/transporters")
def admin_transporters():
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))

    transporters = Transporter.query.filter_by(is_active=True).all()

    return render_template(
        "admin_transporters.html",
        transporters=transporters
    )


@app.route("/admin/products")
def admin_products():
    if "onlineadmin" not in session:
        flash("Please login first")
        return redirect(url_for("login_admin"))

    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        flash("Please login again")
        return redirect(url_for("login_admin"))

    products = Product.query.order_by(Product.product_name, Product.product_id).all()
    return render_template(
        "admin_products.html",
        admin=admin,
        products=products,
        available_quantities=available_quantities(products),
    )


@app.route("/admin/payments")
def admin_payments():
    if "onlineadmin" not in session:
        flash("Please login first")
        return redirect(url_for("login_admin"))

    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        flash("Please login again")
        return redirect(url_for("login_admin"))

    payments = Payment.query.join(Payment.order).order_by(Payment.created_at.desc()).all()
    orders_to_quote = CustomerOrder.query.filter_by(
        status="pending"
    ).order_by(CustomerOrder.order_date.desc()).all()
    available_transporters = (
        Transporter.query.filter_by(is_active=True)
        .order_by(Transporter.trans_fname, Transporter.trans_lname)
        .all()
    )
    payouts = Payout.query.order_by(Payout.created_at.desc()).all()
    bank_accounts = BankAccount.query.order_by(BankAccount.bank_account_id.desc()).all()
    return render_template(
        "admin_payments.html",
        admin=admin,
        payments=payments,
        orders_to_quote=orders_to_quote,
        available_transporters=available_transporters,
        payouts=payouts,
        bank_accounts=bank_accounts,
    )


@app.route("/admin/orders/<int:order_id>/delivery-fee", methods=["POST"])
def set_order_delivery_fee(order_id):
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))
    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        return redirect(url_for("login_admin"))

    order = db.session.get(CustomerOrder, order_id)
    if order is None or order.status != "pending" or any(
        payment.status in ("pending", "successful") for payment in order.payments
    ):
        flash("This order is not available for a delivery-fee quote.", "error")
        return redirect(url_for("admin_payments"))

    try:
        delivery_fee = Decimal(request.form.get("delivery_fee", "").strip())
        if not delivery_fee.is_finite() or delivery_fee <= 0:
            raise InvalidOperation
    except (InvalidOperation, AttributeError):
        flash("Enter a valid delivery fee greater than zero.", "error")
        return redirect(url_for("admin_payments"))

    order.delivery_fee = delivery_fee.quantize(Decimal("0.01"))
    order.delivery_fee_quoted = True
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save order delivery fee.")
        flash("We could not save the delivery-fee quote.", "error")
        return redirect(url_for("admin_payments"))
    flash(f"Delivery fee saved for order #{order.order_id}.", "success")
    return redirect(url_for("admin_payments"))


@app.route("/admin/payouts/<int:payout_id>/mark-paid", methods=["POST"])
def mark_payout_paid(payout_id):
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))
    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        return redirect(url_for("login_admin"))

    payout = db.session.get(Payout, payout_id)
    if payout is None or payout.status != "pending":
        flash("This payout is not available to mark as paid.", "error")
        return redirect(url_for("admin_payments"))
    if not any(payment.status == "successful" for payment in payout.order.payments):
        flash("The customer payment must be verified before a payout can be recorded.", "error")
        return redirect(url_for("admin_payments"))
    if payout.order.status != "delivered":
        flash("The customer, transporter, and all relevant farmers must confirm delivery before payout.", "error")
        return redirect(url_for("admin_payments"))

    bank_account = (
        payout.farmer.bank_account if payout.farmer_id is not None
        else payout.transporter.bank_account
    )
    if bank_account is None:
        flash("The recipient must save bank details before payout.", "error")
        return redirect(url_for("admin_payments"))


    external_reference = request.form.get("external_reference", "").strip()
    if not external_reference or len(external_reference) > 100:
        flash("Enter the bank transfer reference after completing the transfer.", "error")
        return redirect(url_for("admin_payments"))

    payout.status = "paid"
    payout.external_reference = external_reference
    payout.paid_at = datetime.utcnow()
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not record completed manual payout.")
        flash("We could not record the payout.", "error")
        return redirect(url_for("admin_payments"))
    flash("Manual bank payout recorded.", "success")
    return redirect(url_for("admin_payments"))


@app.route("/admin/deliveries")
def admin_deliveries():
    if "onlineadmin" not in session:
        flash("Please login first")
        return redirect(url_for("login_admin"))
    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        flash("Please login again")
        return redirect(url_for("login_admin"))

    orders = (
        CustomerOrder.query.join(CustomerOrder.transporter)
        .filter(CustomerOrder.status.in_(("processing", "delivered")))
        .order_by(CustomerOrder.order_date.desc())
        .all()
    )
    delivery_updates = []
    for order in orders:
        confirmed_actors = {
            (confirmation.confirmer_type, confirmation.confirmer_id)
            for confirmation in order.delivery_confirmations
        }
        farmer_confirmations = []
        for farmer_id in sorted(required_farmer_ids(order)):
            farmer = db.session.get(Farmer, farmer_id)
            farmer_confirmations.append(
                {
                    "name": (
                        f"{farmer.fam_fname} {farmer.fam_lname}"
                        if farmer is not None
                        else f"Farmer #{farmer_id}"
                    ),
                    "confirmed": ("farmer", farmer_id) in confirmed_actors,
                    "confirmed_at": next(
                        (
                            confirmation.confirmed_at
                            for confirmation in order.delivery_confirmations
                            if confirmation.confirmer_type == "farmer"
                            and confirmation.confirmer_id == farmer_id
                        ),
                        None,
                    ),
                }
            )
        delivery_updates.append(
            {
                "order": order,
                "customer_confirmed": ("customer", order.customer_id) in confirmed_actors,
                "transporter_confirmed": (
                    "transporter",
                    order.transporter_id,
                ) in confirmed_actors,
                "farmer_confirmations": farmer_confirmations,
                "confirmations": sorted(
                    order.delivery_confirmations,
                    key=lambda confirmation: confirmation.confirmed_at,
                ),
            }
        )
    return render_template(
        "admin_deliveries.html",
        admin=admin,
        delivery_updates=delivery_updates,
    )


@app.route("/admin/farmers/<int:farmer_id>/delete", methods=["POST"])
def delete_farmer(farmer_id):
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))
    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        return redirect(url_for("login_admin"))

    farmer = db.session.get(Farmer, farmer_id)
    if farmer is None or not farmer.is_active:
        flash("Farmer account not found.", "error")
        return redirect(url_for("admin_farmers"))

    farmer.is_active = False
    for product in farmer.products:
        product.status = "inactive"
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not deactivate farmer account.")
        flash("We could not remove this farmer account.", "error")
        return redirect(url_for("admin_farmers"))
    flash("Farmer account removed; historical orders and payout records were preserved.", "success")
    return redirect(url_for("admin_farmers"))


@app.route("/admin/transporters/<int:transporter_id>/delete", methods=["POST"])
def delete_transporter(transporter_id):
    if "onlineadmin" not in session:
        return redirect(url_for("login_admin"))
    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        return redirect(url_for("login_admin"))

    transporter = db.session.get(Transporter, transporter_id)
    if transporter is None or not transporter.is_active:
        flash("Transporter account not found.", "error")
        return redirect(url_for("admin_transporters"))

    transporter.is_active = False
    for order in transporter.orders:
        if order.status == "processing":
            order.transporter_id = None
            order.status = "confirmed"
            for payout in order.payouts:
                if payout.transporter_id == transporter.trans_id and payout.status == "pending":
                    payout.status = "cancelled"
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not deactivate transporter account.")
        flash("We could not remove this transporter account.", "error")
        return redirect(url_for("admin_transporters"))
    flash("Transporter account removed; historical orders and payout records were preserved.", "success")
    return redirect(url_for("admin_transporters"))


@app.route("/admin/payments/<int:payment_id>/verify", methods=["POST"])
def verify_admin_payment(payment_id):
    if "onlineadmin" not in session:
        flash("Please login first")
        return redirect(url_for("login_admin"))

    admin = db.session.get(Admin, session["onlineadmin"])
    if admin is None:
        session.pop("onlineadmin", None)
        flash("Please login again")
        return redirect(url_for("login_admin"))

    payment = db.session.get(Payment, payment_id)
    if payment is None:
        flash("Payment not found.")
        return redirect(url_for("admin_payments"))
    if payment.status == "successful":
        flash("This payment has already been verified successfully.")
        return redirect(url_for("admin_payments"))

    try:
        if verify_transaction(payment):
            settle_order_inventory(payment.order)
            payment.status = "successful"
            payment.order.status = "confirmed"
            for payout in create_farmer_payouts(payment.order):
                db.session.add(payout)
            db.session.commit()
            flash("Paystack verified the payment and the order is confirmed.", "success")
        else:
            payment.status = "failed"
            db.session.commit()
            flash("Paystack reports that this payment was not completed.", "warning")
    except PaystackError as exc:
        app.logger.warning("Admin Paystack verification failed: %s", exc)
        flash(str(exc), "error")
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
        app.logger.exception("Could not save admin-verified payment.")
        flash("Payment was verified, but the order status could not be updated.", "error")
    return redirect(url_for("admin_payments"))
