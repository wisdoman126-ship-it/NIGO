from flask import render_template,request,redirect,flash,url_for,session,make_response
from pkg import app
from pkg.models import (
    db,
    BankAccount,
    CustomerOrder,
    Payment,
    Payout,
    Transporter,
    TransporterOrderResponse,
)
from sqlalchemy import select, update
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash,check_password_hash
from pkg.payout_service import create_transporter_payout
from pkg.delivery_service import (
    add_confirmation,
    farmers_have_handed_off,
    has_confirmation,
)



@app.route("/transporter/register",methods=["GET","POST"])
def register_transporter():
    if request.method == "POST":
        trans_fname = request.form.get("transfirstname")
        trans_lname = request.form.get("translastname")
        trans_uname = request.form.get("transusername")
        trans_email = request.form.get("transemail")
        trans_phone = request.form.get("transphone")
        trans_address = request.form.get("transaddress")
        password_hash = request.form.get("transpassword")
        trans_confirmpass = request.form.get("transconfirm_password")
        if not trans_fname or not trans_lname or not trans_uname or not trans_email or not trans_phone or not trans_address or not password_hash or not trans_confirmpass:
             flash("all fields are required")
             return render_template("register.html")
        if len(password_hash) < 7:
            flash("passsword must contain at least 7 characters")
            return render_template ("register.html")
        if trans_confirmpass and password_hash != trans_confirmpass:
            flash("password dose not match")
            return render_template("register.html")
        try:
            validate_email(trans_email)
        except EmailNotValidError:
            flash("email not valid")
            return render_template("register.html")
        existing_transporter = Transporter.query.filter_by(trans_email=trans_email).first()
        if existing_transporter:
            flash("this email has being registered to an account")
            return render_template("register.html")
        try:
            password_hash = generate_password_hash(password_hash)
            new_transporter = Transporter(trans_fname=trans_fname,trans_lname=trans_lname,trans_uname=trans_uname,
                                          trans_email=trans_email,trans_phone=trans_phone,trans_address=trans_address,
                                          password_hash=password_hash)
            db.session.add(new_transporter)
            db.session.commit()
            flash("you have registred succesfully,login to start.")
            return redirect(url_for("login_transporter"))
        except SQLAlchemyError:
            flash("this is an issue with the server, refresh and try again")
            return render_template("register.html")
    return render_template("register.html")
            

        
   
        
        
@app.route("/transporter/login",methods=["GET","POST"])
def login_transporter():
    if request.method == "POST":
        trans_email = request.form.get("transemail")
        password_hash = request.form.get("transpassword")
        if trans_email == "" and password_hash == "":
            flash("please inputn your login and password")
            return render_template("transporter_login.html")
       
        if trans_email != None and password_hash != None:
             transporter = Transporter.query.filter_by(trans_email=trans_email).first()
            
             if transporter and transporter.is_active and check_password_hash(transporter.password_hash,password_hash):
                 session["onlinetransporter"] = transporter.trans_id
                 flash("login sucessfully")
                 return redirect(url_for("transporter_dashboard"))
    return render_template("transporter_login.html")
        
    

            
            
@app.route("/transporter/dashboard")
def transporter_dashboard():
    
    
    if "onlinetransporter" not in session:
        flash("please login to access this page")
        return redirect(url_for("login_transporter"))
    trans_id = session["onlinetransporter"]
    transporter = Transporter.query.get(trans_id)
    if transporter is None or not transporter.is_active:
        session.pop("onlinetransporter", None)
        flash("Transporter account not found or inactive. Please login again.")
            
        return redirect(url_for("login_transporter"))

    declined_responses = select(TransporterOrderResponse.response_id).filter(
        TransporterOrderResponse.order_id == CustomerOrder.order_id,
        TransporterOrderResponse.transporter_id == transporter.trans_id,
        TransporterOrderResponse.response == "declined",
    )
    available_orders = CustomerOrder.query.join(CustomerOrder.payments).filter(
        Payment.status == "successful",
        CustomerOrder.delivery_fee_quoted.is_(True),
        CustomerOrder.transporter_id.is_(None),
        CustomerOrder.status == "confirmed",
        ~declined_responses.exists(),
    ).order_by(CustomerOrder.order_date.desc()).all()
    assigned_orders = CustomerOrder.query.filter_by(
        transporter_id=transporter.trans_id
    ).order_by(CustomerOrder.order_date.desc()).all()
    farmer_handoffs = {
        order.order_id: farmers_have_handed_off(order)
        for order in assigned_orders
    }
    payouts = Payout.query.filter_by(
        transporter_id=transporter.trans_id
    ).order_by(Payout.created_at.desc()).all()
        
    response= make_response(
            render_template(
            "transporters_dashboard.html",
            transporter=transporter,
            available_orders=available_orders,
            assigned_orders=assigned_orders,
            farmer_handoffs=farmer_handoffs,
            payouts=payouts,
    ))
        
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response


@app.route("/transporter/orders/<int:order_id>/accept", methods=["POST"])
def accept_order(order_id):
    transporter = _current_transporter()
    if transporter is None:
        return redirect(url_for("login_transporter"))

    order = db.session.get(CustomerOrder, order_id)
    if (
        order is None
        or order.status != "confirmed"
        or not order.delivery_fee_quoted
        or order.transporter_id is not None
        or not any(payment.status == "successful" for payment in order.payments)
        or TransporterOrderResponse.query.filter_by(
            order_id=order_id,
            transporter_id=transporter.trans_id,
        ).first()
    ):
        flash("This order is no longer available to accept.")
        return redirect(url_for("transporter_dashboard"))

    result = db.session.execute(
        update(CustomerOrder)
        .where(
            CustomerOrder.order_id == order_id,
            CustomerOrder.status == "confirmed",
            CustomerOrder.transporter_id.is_(None),
        )
        .values(
            transporter_id=transporter.trans_id,
            status="processing",
        )
    )
    if result.rowcount != 1:
        db.session.rollback()
        flash("Another transporter has already accepted this order.")
        return redirect(url_for("transporter_dashboard"))

    db.session.add(
        TransporterOrderResponse(
            order_id=order_id,
            transporter_id=transporter.trans_id,
            response="accepted",
        )
    )
    payout = create_transporter_payout(order, transporter.trans_id)
    if payout is not None:
        db.session.add(payout)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not accept transporter order.")
        flash("We could not accept this delivery. Please try again.")
        return redirect(url_for("transporter_dashboard"))
    flash("Delivery accepted. The customer destination is shown in Active Deliveries.")
    return redirect(url_for("transporter_dashboard"))


@app.route("/transporter/orders/<int:order_id>/confirm-delivered", methods=["POST"])
def confirm_delivery_delivered(order_id):
    transporter = _current_transporter()
    if transporter is None:
        return redirect(url_for("login_transporter"))

    order = db.session.get(CustomerOrder, order_id)
    if (
        order is None
        or order.transporter_id != transporter.trans_id
        or order.status != "processing"
        or not any(payment.status == "successful" for payment in order.payments)
        or not farmers_have_handed_off(order)
    ):
        flash("This delivery cannot be reported as delivered.")
        return redirect(url_for("transporter_dashboard"))
    if has_confirmation(order, "transporter", transporter.trans_id):
        flash("You have already reported this delivery.")
        return redirect(url_for("transporter_dashboard"))

    add_confirmation(order, "transporter", transporter.trans_id)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save transporter delivery confirmation.")
        flash("We could not submit your delivery report. Please try again.")
        return redirect(url_for("transporter_dashboard"))
    app.logger.info(
        "Transporter %s reported delivery for order %s.",
        transporter.trans_id,
        order.order_id,
    )
    flash("Delivery reported to the admin. Customer and farmer confirmations are still required.")
    return redirect(url_for("transporter_dashboard"))


@app.route("/transporter/orders/<int:order_id>/decline", methods=["POST"])
def decline_order(order_id):
    transporter = _current_transporter()
    if transporter is None:
        return redirect(url_for("login_transporter"))

    order = db.session.get(CustomerOrder, order_id)
    if (
        order is None
        or order.status != "confirmed"
        or not order.delivery_fee_quoted
        or order.transporter_id is not None
        or not any(payment.status == "successful" for payment in order.payments)
        or TransporterOrderResponse.query.filter_by(
            order_id=order_id,
            transporter_id=transporter.trans_id,
        ).first()
    ):
        flash("This order is no longer available to decline.")
        return redirect(url_for("transporter_dashboard"))

    db.session.add(
        TransporterOrderResponse(
            order_id=order_id,
            transporter_id=transporter.trans_id,
            response="declined",
        )
    )
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not record transporter declined order.")
        flash("We could not record your response. Please try again.")
        return redirect(url_for("transporter_dashboard"))
    flash("Order declined. It remains available to other transporters.")
    return redirect(url_for("transporter_dashboard"))


def _current_transporter():
    if "onlinetransporter" not in session:
        flash("Please login to access this page.")
        return None
    transporter = db.session.get(Transporter, session["onlinetransporter"])
    if transporter is None or not transporter.is_active:
        session.pop("onlinetransporter", None)
        flash("Transporter account not found or inactive. Please login again.")
        return None
    return transporter


@app.route("/transporter/bank-account", methods=["POST"])
def save_transporter_bank_account():
    transporter = _current_transporter()
    if transporter is None:
        return redirect(url_for("login_transporter"))

    bank_name = request.form.get("bank_name", "").strip()
    account_name = request.form.get("account_name", "").strip()
    account_number = request.form.get("account_number", "").strip()
    if (
        not bank_name
        or len(bank_name) > 100
        or not account_name
        or len(account_name) > 150
        or len(account_number) != 10
        or not account_number.isdigit()
    ):
        flash("Enter a bank name, account name, and valid 10-digit account number.")
        return redirect(url_for("transporter_dashboard"))

    bank_account = transporter.bank_account or BankAccount(transporter=transporter)
    bank_account.bank_name = bank_name
    bank_account.account_name = account_name
    bank_account.account_number = account_number
    db.session.add(bank_account)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save transporter bank details.")
        flash("We could not save your bank details. Please try again.")
        return redirect(url_for("transporter_dashboard"))
    flash("Your bank details have been saved.")
    return redirect(url_for("transporter_dashboard"))


@app.route("/transporter/logout",methods=["GET","POST"])
def transporter_logout():
    session.pop("onlinetransporter",None)
    flash("you have logged out sucessfuly,sucess")
    return redirect(url_for("login_transporter"))