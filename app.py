from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from models import db, User, Transaction
from utils import calculate_age, generate_account_number
from models import FixedDeposit

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect(url_for("login"))


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        first_name = request.form["first_name"]
        middle_name = request.form["middle_name"]
        last_name = request.form["last_name"]

        dob = datetime.strptime(request.form["dob"], "%Y-%m-%d")

        aadhaar = request.form["aadhaar"]
        pan = request.form["pan"]

        mobile = request.form["mobile"]
        email = request.form["email"]
        password = request.form["password"]

        # VALIDATIONS
        if calculate_age(dob) < 18:
            flash("Must be 18+")
            return redirect(url_for("register"))

        if not aadhaar.isdigit() or len(aadhaar) != 12:
            flash("Invalid Aadhaar number")
            return redirect(url_for("register"))

        if len(pan) != 10:
            flash("Invalid PAN number")
            return redirect(url_for("register"))

        # Generate account number
        account_number = generate_account_number(aadhaar, pan)

        # Prevent duplicates
        existing = User.query.filter_by(account_number=account_number).first()
        if existing:
            account_number += str(existing.id + 1)

        hashed_password = generate_password_hash(password)

        user = User(
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            dob=dob,
            aadhaar=aadhaar,
            pan=pan,
            mobile=mobile,
            email=email,
            password=hashed_password,
            account_number=account_number
        )

        db.session.add(user)
        db.session.commit()

        flash("Account created successfully")
        return redirect(url_for("login"))

    return render_template("register.html")
@app.route("/transactions")
def transactions():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get(user_id)

    transactions = Transaction.query.filter(
        (Transaction.sender_account == user.account_number) |
        (Transaction.receiver_account == user.account_number)
    ).order_by(Transaction.timestamp.desc()).all()

    return render_template("transactions.html", transactions=transactions, user=user)
@app.route("/fd")
def fd_page():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get(user_id)

    fds = FixedDeposit.query.filter_by(user_id=user_id).all()

    return render_template("fd.html", user=user, fds=fds)
@app.route("/create_fd", methods=["POST"])
def create_fd():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get(user_id)

    amount = float(request.form["amount"])
    duration = int(request.form["duration"])

    interest_rate = 7.0  # fixed

    if user.balance < amount:
        flash("Insufficient balance")
        return redirect(url_for("fd_page"))

    # Calculate maturity
    maturity_amount = amount + (amount * interest_rate * duration) / (100 * 12)

    # Deduct balance
    user.balance -= amount

    # Create FD
    fd = FixedDeposit(
        user_id=user_id,
        amount=amount,
        interest_rate=interest_rate,
        duration=duration,
        maturity_amount=maturity_amount
    )

    db.session.add(fd)

    # 🔥 ADD THIS (TRANSACTION ENTRY)
    fd_transaction = Transaction(
        sender_account=user.account_number,
        receiver_account="FD_ACCOUNT",
        amount=amount,
        type="debit"
    )

    db.session.add(fd_transaction)

    db.session.commit()

    flash("FD Created Successfully")
    return redirect(url_for("fd_page"))

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            return redirect(url_for("dashboard"))

        flash("Invalid credentials")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get(user_id)

    transactions = Transaction.query.filter(
        (Transaction.sender_account == user.account_number) |
        (Transaction.receiver_account == user.account_number)
    ).order_by(Transaction.timestamp.desc()).limit(5)

    return render_template("dashboard.html", user=user, transactions=transactions)


# ---------------- TRANSFER PAGE ----------------
@app.route("/transfer_page")
def transfer_page():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    return render_template("transfer.html")


# ---------------- TRANSFER LOGIC ----------------
@app.route("/transfer", methods=["POST"])
def transfer():
    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("login"))

    sender = User.query.get(user_id)

    receiver_acc = request.form["receiver"]
    amount = float(request.form["amount"])

    receiver = User.query.filter_by(account_number=receiver_acc).first()

    if not receiver:
        flash("Receiver not found")
        return redirect(url_for("transfer_page"))

    if sender.account_number == receiver.account_number:
        flash("Cannot transfer to yourself")
        return redirect(url_for("transfer_page"))

    if sender.balance < amount:
        flash("Insufficient balance")
        return redirect(url_for("transfer_page"))

    # Perform transaction
    sender.balance -= amount
    receiver.balance += amount

    # Record transactions
    debit = Transaction(
        sender_account=sender.account_number,
        receiver_account=receiver.account_number,
        amount=amount,
        type="debit"
    )

    credit = Transaction(
        sender_account=sender.account_number,
        receiver_account=receiver.account_number,
        amount=amount,
        type="credit"
    )

    db.session.add(debit)
    db.session.add(credit)
    db.session.commit()

    flash("Transfer successful")
    return redirect(url_for("dashboard"))


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN ----------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)