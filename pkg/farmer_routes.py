from flask import render_template,request,redirect,flash,url_for,make_response,session
from pkg import app
from werkzeug.security import generate_password_hash,check_password_hash
from pkg.models import (
    db,
    BankAccount,
    CartReservation,
    CustomerOrder,
    Farmer,
    OrderItem,
    Product,
    Category,
)
from sqlalchemy import text,select
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import SQLAlchemyError
import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
from pkg.models import ProductPicture
from pkg.delivery_service import add_confirmation, has_confirmation
from pkg.inventory_service import available_quantities



@app.route("/farmer/register", methods=["GET", "POST"])
def farmer_register():

    if request.method == "POST":

        fam_fname = request.form.get("famfname")
        fam_lname = request.form.get("famlname")
        fam_email = request.form.get("famemail")
        fam_uname = request.form.get("famusername")
        fam_address = request.form.get("famaddress")
        fam_phone = request.form.get("famphone")
        password_hash = request.form.get("fampass")
        fam_confirm_password = request.form.get("famconfirmpassword")

        if not fam_fname or not fam_lname or not fam_email or not fam_uname or not fam_address or not fam_phone or not password_hash or not fam_confirm_password:
            flash("please fill in all required field")
            return render_template("register.html")

        if len(password_hash) < 7:
            flash("password must be at least seven chararcters")
            return render_template("register.html")

        if fam_confirm_password and password_hash != fam_confirm_password:
            flash("password dose not match")
            return render_template("register.html")

        try:
            validate_email(fam_email)
        except EmailNotValidError:
            flash("emailadress not valid")
            return render_template("register.html")

        existing_farmer = Farmer.query.filter_by(fam_email=fam_email).first()

        if existing_farmer:
            flash("this email already has an account")
            return render_template("register.html")

        try:
            password_hash = generate_password_hash(password_hash)

            new_farmer = Farmer(
                fam_fname=fam_fname,
                fam_lname=fam_lname,
                fam_uname=fam_uname,
                fam_email=fam_email,
                fam_address=fam_address,
                fam_phone=fam_phone,
                password_hash=password_hash,
            )

            db.session.add(new_farmer)
            db.session.commit()

            flash("registered,successfully! login in to start....")
            return redirect(url_for("login_farmer"))

        except SQLAlchemyError:
            db.session.rollback()
            flash("this is an issue with the server, try again or refresh the page")
            return render_template("register.html")
            return render_template("register.html", message="An error occurred while registering. Please try again.")

        try:
            msg = Message(
                subject="Welcome to NIGO! 🌱",
                recipients=[new_farmer.fam_email]
            )

            msg.body = f"""
            Dear {new_farmer.fam_fname},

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

        except Exception as e:
            print("Welcome email error:", e)

            flash(
                "Registration successful, but we could not send your welcome email.",
                "warning"
            )

            return redirect(url_for("login_farmer"))

    return render_template("register.html")



@app.route("/farmer/login",methods=["GET","POST"])
def login_farmer():
    if request.method == "POST":
        fam_email = request.form.get("famemail")
        password_hash = request.form.get("fampass")
        if not fam_email or not password_hash:
            flash("invalid password or email")
            return redirect(url_for("login_farmer"))
        try:
            if fam_email != None and password_hash != None:
                
                
                farmer = Farmer.query.filter_by(fam_email=fam_email).first()
                if farmer and farmer.is_active and check_password_hash(farmer.password_hash, password_hash):
                    session["onlinefarmer"] = farmer.fam_id
                    flash(f"login successful,{farmer.fam_uname}")
                    return redirect(url_for("farmer_dashboard"))
                else:
                    flash("invalid email or password", "error")
                    return render_template("farmer_login.html")
            else:
                return render_template("farmer_login.html")
            
        except SQLAlchemyError:
            flash("this is an issue with the server, try again or refresh the page")
            return render_template("farmer_login.html")
    return render_template("farmer_login.html")


@app.route("/farmer/dashboard")
def farmer_dashboard():
    
    if "onlinefarmer" not in session:    #     flash("please login to access this page")
        return redirect(url_for("login_farmer"))
    farmer_id = session["onlinefarmer"]
    farmer = Farmer.query.get(farmer_id)
    if farmer is None or not farmer.is_active:
        session.pop("onlinefarmer", None)
        flash("Farmer account not found or inactive. Please login again.")
        
        return redirect(url_for("login_farmer"))
    products = (
        Product.query.filter(
            Product.farmer_id == farmer.fam_id,
            Product.status == "available",
        )
        .order_by(Product.product_id.desc())
        .all()
    )
    farmer_delivery_orders = []
    orders = (
        CustomerOrder.query.join(OrderItem)
        .join(Product)
        .filter(
            Product.farmer_id == farmer.fam_id,
            CustomerOrder.transporter_id.isnot(None),
            CustomerOrder.status.in_(("processing", "delivered")),
        )
        .distinct()
        .order_by(CustomerOrder.order_date.desc())
        .all()
    )
    for order in orders:
        farmer_delivery_orders.append(
            {
                "order": order,
                "confirmed": has_confirmation(order, "farmer", farmer.fam_id),
                "transporter_reported": has_confirmation(
                    order,
                    "transporter",
                    order.transporter_id,
                ),
            }
        )
    
    response= make_response(
        render_template(
        "farmers_dashboard.html",
        farmer=farmer,
        products=products,
        available_quantities=available_quantities(products),
        payouts=farmer.payouts,
        farmer_delivery_orders=farmer_delivery_orders,
    ))
    
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response


@app.route("/farmer/orders/<int:order_id>/confirm-handoff", methods=["POST"])
def confirm_farmer_handoff(order_id):
    if "onlinefarmer" not in session:
        return redirect(url_for("login_farmer"))

    farmer = db.session.get(Farmer, session["onlinefarmer"])
    if farmer is None or not farmer.is_active:
        session.pop("onlinefarmer", None)
        return redirect(url_for("login_farmer"))

    order = db.session.get(CustomerOrder, order_id)
    has_farmer_items = (
        order is not None
        and OrderItem.query.join(Product)
        .filter(
            OrderItem.order_id == order_id,
            Product.farmer_id == farmer.fam_id,
        )
        .first()
        is not None
    )
    if (
        not has_farmer_items
        or order.transporter_id is None
        or order.status not in ("processing", "delivered")
        or not any(payment.status == "successful" for payment in order.payments)
    ):
        flash("This order is not ready for farmer handoff confirmation.")
        return redirect(url_for("farmer_dashboard"))
    if has_confirmation(order, "farmer", farmer.fam_id):
        flash("You have already confirmed this handoff.")
        return redirect(url_for("farmer_dashboard"))

    add_confirmation(order, "farmer", farmer.fam_id)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save farmer delivery confirmation.")
        flash("We could not save your handoff confirmation. Please try again.")
        return redirect(url_for("farmer_dashboard"))
    app.logger.info(
        "Farmer %s confirmed handoff for order %s.",
        farmer.fam_id,
        order.order_id,
    )
    if order.status == "delivered":
        flash("Handoff confirmed. All required parties have confirmed delivery.", "success")
    else:
        flash("Handoff confirmation sent to the admin. Other confirmations are still required.")
    return redirect(url_for("farmer_dashboard"))


@app.route("/farmer/products/<int:product_id>/delete", methods=["POST"])
def delete_farmer_product(product_id):
    if "onlinefarmer" not in session:
        return redirect(url_for("login_farmer"))

    farmer = db.session.get(Farmer, session["onlinefarmer"])
    if farmer is None or not farmer.is_active:
        session.pop("onlinefarmer", None)
        return redirect(url_for("login_farmer"))

    product = db.session.get(Product, product_id)
    if product is None or product.farmer_id != farmer.fam_id:
        flash("Product not found in your listings.", "error")
        return redirect(url_for("farmer_dashboard"))
    if product.status == "inactive":
        flash("This product has already been removed.", "error")
        return redirect(url_for("farmer_dashboard"))

    # Keep order history intact while removing this product from the marketplace.
    CartReservation.query.filter_by(
        product_id=product.product_id,
        order_id=None,
    ).delete(synchronize_session=False)
    product.status = "inactive"
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Farmer %s could not remove product %s.",
            farmer.fam_id,
            product_id,
        )
        flash("We could not remove your product. Please try again.", "error")
        return redirect(url_for("farmer_dashboard"))

    flash("Product removed from the marketplace.", "success")
    return redirect(url_for("farmer_dashboard"))


@app.route("/farmer/bank-account", methods=["POST"])
def save_farmer_bank_account():
    if "onlinefarmer" not in session:
        return redirect(url_for("login_farmer"))

    farmer = db.session.get(Farmer, session["onlinefarmer"])
    if farmer is None or not farmer.is_active:
        session.pop("onlinefarmer", None)
        return redirect(url_for("login_farmer"))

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
        return redirect(url_for("farmer_dashboard"))

    bank_account = farmer.bank_account or BankAccount(farmer=farmer)
    bank_account.bank_name = bank_name
    bank_account.account_name = account_name
    bank_account.account_number = account_number
    db.session.add(bank_account)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Could not save farmer bank details.")
        flash("We could not save your bank details. Please try again.")
        return redirect(url_for("farmer_dashboard"))
    flash("Your bank details have been saved.")
    return redirect(url_for("farmer_dashboard"))


@app.route("/farmer/logout",methods=["GET","POST"])
def farmer_logout():
    session.pop("onlinefarmer")
    flash("you have logged out sucessfuly",None)
    return redirect(url_for("login_farmer"))

@app.route("/category")
def cat():
    cat_name = input("enter a category name")
    new_cat = Category (category_name=cat_name)
    db.session.add(new_cat)
    db.session.commit()
    return "sucess"
    

@app.route("/famer/addproduct", methods=["GET", "POST"])
def add_product():
    if "onlinefarmer" not in session:
        flash("login to add product")
        return redirect(url_for("login_farmer"))

    farmer = db.session.get(Farmer, session["onlinefarmer"])

    if farmer is None or not farmer.is_active:
        session.pop("onlinefarmer", None)
        return redirect(url_for("login_farmer"))
    categories = Category.query.all()

    if request.method == "POST":
        name = request.form.get("product_name")
        description = request.form.get("product_description")
        price_text = request.form.get("product_price")
        quantity_text = request.form.get("product_quantity")
        location = request.form.get("product_location", "").strip()
        category_id_text = request.form.get("category_id")

        if not all([name, description, price_text, quantity_text, location,category_id_text]):
            flash("all fields are required")
            return render_template("add_product.html", categories=categories)
        if len(location) > 255:
            flash("Product location must be 255 characters or fewer.")
            return render_template("add_product.html", categories=categories)

        try:
            price = float(price_text)
            quantity = int(quantity_text)

            if price <= 0 or quantity <= 0:
                raise ValueError
            category_id = int(category_id_text)
            category = db.session.get(Category, category_id)

            if category is None:
                flash("Please select a valid category.")
                return render_template("add_product.html", categories=categories)

        except ValueError:
            flash("enter a valid positive price and quantity")
            return render_template("add_product.html", categories=categories)

        # Get and validate the image before saving the product
        image = request.files.get("product_image")

        if not image or not image.filename:
            flash("Please upload a product image.", "danger")
            return render_template("add_product.html", categories=categories)

        filename = secure_filename(image.filename)
        extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if extension not in {"jpg", "jpeg", "png", "webp"}:
            flash("Upload a JPG, PNG or WEBP image.", "danger")
            return render_template("add_product.html", categories=categories)

        upload_folder = os.path.join(current_app.static_folder, "uploads")
        os.makedirs(upload_folder, exist_ok=True)

        image_filename = f"{uuid.uuid4().hex}.{extension}"
        image_path = os.path.join(upload_folder, image_filename)

        try:
            add_product = Product(
                product_name=name,
                description=description,
                location=location,
                price=price,
                quantity=quantity,
                farmer_id=farmer.fam_id,
                category_id=category.category_id
            )

            db.session.add(add_product)
            db.session.flush()

            picture = ProductPicture(
                image_url=f"uploads/{image_filename}",
                is_primary=True,
                product_id=add_product.product_id
            )

            db.session.add(picture)

            image.save(image_path)
            db.session.commit()

            flash("Product added successfully!", "success")
            return redirect(url_for("farmer_dashboard"))

        except SQLAlchemyError as e:
            db.session.rollback()

            if os.path.exists(image_path):
                os.remove(image_path)

            current_app.logger.exception("Error adding product")
            flash("There is an issue saving your product. Please try again.")
            return render_template("add_product.html", categories=categories)

    return render_template("add_product.html",categories=categories)
    
   