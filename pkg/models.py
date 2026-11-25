from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
db = SQLAlchemy()



class Customer(db.Model):
    __tablename__ = "customers"
    cust_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    cust_fname= db.Column(db.String(255),nullable=False)
    cust_lname= db.Column(db.String(255),nullable=False)
    cust_uname= db.Column(db.String(255),nullable=False)
    cust_email= db.Column(db.String(255),nullable=False)
    cust_address= db.Column(db.String(255),nullable=False)
    password_hash= db.Column(db.String(255),nullable=False)
    cust_phone = db.Column(db.String(20),nullable=False)
    cust_datereg = db.Column(db.DateTime,default=datetime.utcnow)
    orders = db.relationship(
    "CustomerOrder",
    back_populates="customer"
)
    
    


class Farmer(db.Model):
    __tablename__ = "farmers"
    fam_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    fam_fname= db.Column(db.String(255),nullable=False)
    fam_lname= db.Column(db.String(255),nullable=False)
    fam_uname= db.Column(db.String(255),nullable=False)
    fam_email= db.Column(db.String(255),nullable=False,unique=True)
    fam_address= db.Column(db.String(255),nullable=False)
    password_hash= db.Column(db.String(255),nullable=False)
    fam_phone = db.Column(db.String(20),nullable=False)
    fam_datereg = db.Column(db.DateTime,default=datetime.utcnow)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    
    products = db.relationship(
        "Product",
        back_populates="farmer"
    )
    bank_account = db.relationship(
        "BankAccount",
        back_populates="farmer",
        uselist=False,
        cascade="all, delete-orphan",
    )
    payouts = db.relationship("Payout", back_populates="farmer")
    
    
    
class Transporter(db.Model):
    
    __tablename__ = "transporters"
    trans_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    trans_fname= db.Column(db.String(255),nullable=False)
    trans_lname= db.Column(db.String(255),nullable=False)
    trans_uname= db.Column(db.String(255),nullable=False)
    trans_email= db.Column(db.String(255),nullable=False,unique=True)
    trans_address= db.Column(db.String(255),nullable=False)
    password_hash= db.Column(db.String(255),nullable=False)
    trans_phone = db.Column(db.String(20),nullable=False)
    trans_datereg = db.Column(db.DateTime,default=datetime.utcnow)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    orders = db.relationship(
    "CustomerOrder",
    back_populates="transporter"
)
    bank_account = db.relationship(
        "BankAccount",
        back_populates="transporter",
        uselist=False,
        cascade="all, delete-orphan",
    )
    payouts = db.relationship("Payout", back_populates="transporter")
         
         
        
class Admin(db.Model):
    __tablename__ = "admins"
    admin_id = db.Column(db.Integer,primary_key=True,autoincrement=True)
    admin_fname = db.Column(db.String(255),nullable=False)
    admin_lname = db.Column(db.String(255),nullable=False)
    admin_username = db.Column(db.String(255),nullable=False)
    admin_email = db.Column(db.String(255),nullable=False)
    password_hash = db.Column(db.String(255),nullable=False)
    admin_datereg = db.Column(db.DateTime,default=datetime.utcnow)
    
    



class Category(db.Model):
    __tablename__ = "category"

    category_id = db.Column(
        db.Integer,
        primary_key=True
    )

    category_name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    description = db.Column(
        db.String(255)
    )

    # Relationship with Product
    products = db.relationship(
        "Product",
        back_populates="category"
    )
    
class Product(db.Model):
    __tablename__ = "product"

    product_id = db.Column(
        db.Integer,
        primary_key=True
    )

    product_name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    location = db.Column(
        db.String(255),
        nullable=True,
    )

    price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    unit = db.Column(
        db.String(30),
        nullable=False,
        default="kg"
    )

    status = db.Column(
        db.Enum(
            "available",
            "out_of_stock",
            "inactive",
            name="product_status"
        ),
        nullable=False,
        default="available"
    )

    # Foreign keys
    farmer_id = db.Column(
        db.Integer,
        db.ForeignKey("farmers.fam_id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("category.category_id"),
        nullable=False
    )

    # Relationships
    farmer = db.relationship(
        "Farmer",
        back_populates="products"
    )

    category = db.relationship(
        "Category",
        back_populates="products"
    )

    pictures = db.relationship(
        "ProductPicture",
        back_populates="product",
        cascade="all, delete-orphan"
    )
    
    
    
class ProductPicture(db.Model):
    __tablename__ = "product_picture"

    picture_id = db.Column(
        db.Integer,
        primary_key=True
    )

    image_url = db.Column(
        db.String(500),
        nullable=False
    )

    is_primary = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("product.product_id"),
        nullable=False
    )

    product = db.relationship(
        "Product",
        back_populates="pictures"
    )
    
    
class CartReservation(db.Model):
    __tablename__ = "cart_reservation"
    __table_args__ = (
        db.UniqueConstraint(
            "customer_id",
            "product_id",
            "order_id",
            name="uq_cart_reservation_customer_product_order",
        ),
        db.CheckConstraint("quantity > 0", name="ck_cart_reservation_positive_quantity"),
    )

    reservation_id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.cust_id"),
        nullable=False,
    )
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("product.product_id"),
        nullable=False,
    )
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=True,
    )


    
    
    



class CustomerOrder(db.Model):
    __tablename__ = "customer_order"

    order_id = db.Column(
        db.Integer,
        primary_key=True
    )

    order_date = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    status = db.Column(
        db.Enum(
            "pending",
            "confirmed",
            "processing",
            "shipped",
            "delivered",
            "cancelled",
            name="order_status"
        ),
        nullable=False,
        default="pending"
    )

    delivery_address = db.Column(
        db.String(255),
        nullable=False
    )

    total_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0
    )
    delivery_fee = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    delivery_fee_quoted = db.Column(db.Boolean, nullable=False, default=False)

    # Customer who placed the order
    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.cust_id"),
        nullable=False
    )

    # Transporter assigned to deliver it
    transporter_id = db.Column(
        db.Integer,
        db.ForeignKey("transporters.trans_id"),
        nullable=True
    )

    customer = db.relationship(
        "Customer",
        back_populates="orders"
    )

    transporter = db.relationship(
        "Transporter",
        back_populates="orders"
    )

    items = db.relationship(
        "OrderItem",
        back_populates="customer_order",
        cascade="all, delete-orphan"
    )
    payments = db.relationship(
        "Payment",
        back_populates="order",
        cascade="all, delete-orphan"
    )
    payouts = db.relationship("Payout", back_populates="order")
    transporter_responses = db.relationship(
        "TransporterOrderResponse",
        back_populates="order",
        cascade="all, delete-orphan",
    )
    delivery_confirmations = db.relationship(
        "DeliveryConfirmation",
        back_populates="order",
        cascade="all, delete-orphan",
    )
    
    
class OrderItem(db.Model):
    __tablename__ = "order_item"

    order_item_id = db.Column(
        db.Integer,
        primary_key=True
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    unit_price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("product.product_id"),
        nullable=False
    )

    customer_order = db.relationship(
        "CustomerOrder",
        back_populates="items"
    )

    product = db.relationship(
        "Product"
    )


class Payment(db.Model):
    __tablename__ = "payment"

    payment_id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(100), nullable=False, unique=True)
    amount_kobo = db.Column(db.Integer, nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="NGN")
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=False,
    )

    order = db.relationship("CustomerOrder", back_populates="payments")


class BankAccount(db.Model):
    __tablename__ = "bank_account"
    __table_args__ = (
        db.CheckConstraint(
            "(farmer_id IS NOT NULL AND transporter_id IS NULL) OR "
            "(farmer_id IS NULL AND transporter_id IS NOT NULL)",
            name="ck_bank_account_single_owner",
        ),
    )

    bank_account_id = db.Column(db.Integer, primary_key=True)
    bank_name = db.Column(db.String(100), nullable=False)
    account_name = db.Column(db.String(150), nullable=False)
    account_number = db.Column(db.String(10), nullable=False)
    farmer_id = db.Column(
        db.Integer,
        db.ForeignKey("farmers.fam_id"),
        unique=True,
        nullable=True,
    )
    transporter_id = db.Column(
        db.Integer,
        db.ForeignKey("transporters.trans_id"),
        unique=True,
        nullable=True,
    )

    farmer = db.relationship("Farmer", back_populates="bank_account")
    transporter = db.relationship("Transporter", back_populates="bank_account")


class Payout(db.Model):
    __tablename__ = "payout"
    __table_args__ = (
        db.UniqueConstraint("order_id", "farmer_id", name="uq_payout_order_farmer"),
        db.UniqueConstraint("order_id", "transporter_id", name="uq_payout_order_transporter"),
        db.CheckConstraint(
            "(farmer_id IS NOT NULL AND transporter_id IS NULL) OR "
            "(farmer_id IS NULL AND transporter_id IS NOT NULL)",
            name="ck_payout_single_recipient",
        ),
    )

    payout_id = db.Column(db.Integer, primary_key=True)
    gross_amount = db.Column(db.Numeric(12, 2), nullable=False)
    commission_amount = db.Column(db.Numeric(12, 2), nullable=False)
    net_amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    external_reference = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    paid_at = db.Column(db.DateTime, nullable=True)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=False,
    )
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmers.fam_id"), nullable=True)
    transporter_id = db.Column(
        db.Integer,
        db.ForeignKey("transporters.trans_id"),
        nullable=True,
    )

    order = db.relationship("CustomerOrder", back_populates="payouts")
    farmer = db.relationship("Farmer", back_populates="payouts")
    transporter = db.relationship("Transporter", back_populates="payouts")


class TransporterOrderResponse(db.Model):
    __tablename__ = "transporter_order_response"
    __table_args__ = (
        db.UniqueConstraint(
            "order_id",
            "transporter_id",
            name="uq_transporter_order_response",
        ),
    )

    response_id = db.Column(db.Integer, primary_key=True)
    response = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=False,
    )
    transporter_id = db.Column(
        db.Integer,
        db.ForeignKey("transporters.trans_id"),
        nullable=False,
    )

    order = db.relationship("CustomerOrder", back_populates="transporter_responses")
    transporter = db.relationship("Transporter")


class DeliveryConfirmation(db.Model):
    __tablename__ = "delivery_confirmation"
    __table_args__ = (
        db.UniqueConstraint(
            "order_id",
            "confirmer_type",
            "confirmer_id",
            name="uq_delivery_confirmation_actor",
        ),
        db.CheckConstraint(
            "confirmer_type IN ('transporter', 'customer', 'farmer')",
            name="ck_delivery_confirmation_type",
        ),
    )

    confirmation_id = db.Column(db.Integer, primary_key=True)
    confirmer_type = db.Column(db.String(20), nullable=False)
    confirmer_id = db.Column(db.Integer, nullable=False)
    confirmed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("customer_order.order_id"),
        nullable=False,
    )

    order = db.relationship("CustomerOrder", back_populates="delivery_confirmations")
