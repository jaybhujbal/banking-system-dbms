from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    first_name = db.Column(db.String(50))
    middle_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))

    dob = db.Column(db.Date)

    aadhaar = db.Column(db.String(12), unique=True)
    pan = db.Column(db.String(10), unique=True)

    mobile = db.Column(db.String(10), unique=True)
    email = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(200))
    account_number = db.Column(db.String(20), unique=True)

    balance = db.Column(db.Float, default=10000.0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    sender_account = db.Column(db.String(20))
    receiver_account = db.Column(db.String(20))

    amount = db.Column(db.Float)

    type = db.Column(db.String(20))  # debit / credit

    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
class FixedDeposit(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    amount = db.Column(db.Float)
    interest_rate = db.Column(db.Float)
    duration = db.Column(db.Integer)  # in months

    maturity_amount = db.Column(db.Float)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)