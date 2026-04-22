from app import app
from models import db, User, Transaction
import random


def simulate_transactions(n=500):
    users = User.query.all()

    if len(users) < 2:
        print("❌ Not enough users")
        return

    for _ in range(n):
        sender = random.choice(users)
        receiver = random.choice(users)

        if sender.id == receiver.id:
            continue

        amount = random.randint(10, 500)

        # Skip if insufficient balance
        if sender.balance < amount:
            continue

        # Perform transaction
        sender.balance -= amount
        receiver.balance += amount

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

    print(f"✅ {n} transactions simulated!")


if __name__ == "__main__":
    with app.app_context():
        simulate_transactions(500)