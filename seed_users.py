from app import app
from models import db, User
from werkzeug.security import generate_password_hash
from datetime import datetime
import random
import string


# 👇 REALISTIC NAME LISTS
first_names = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Krishna",
    "Ishaan", "Rohan", "Rahul", "Karan", "Yash",
    "Neha", "Priya", "Anjali", "Sneha", "Pooja",
    "Riya", "Kavya", "Aditi", "Meera", "Sanya"
]

last_names = [
    "Sharma", "Verma", "Patel", "Gupta", "Mehta",
    "Joshi", "Reddy", "Nair", "Iyer", "Kulkarni",
    "Deshmukh", "Chavan", "Jadhav", "Pawar", "Patil"
]


def generate_random_string(length):
    return ''.join(random.choices(string.ascii_uppercase, k=length))


def generate_unique_name(index):
    first = random.choice(first_names)
    last = random.choice(last_names)
    return f"{first}{index}", last


def generate_users(n=400):
    users = []

    # 🔥 Get current number of users
    existing_count = User.query.count()

    for i in range(existing_count, existing_count + n):
        first_name, last_name = generate_unique_name(i)
        middle_name = "Test"

        dob = datetime(2000, 1, 1)

        # Ensure uniqueness with retry
        while True:
            aadhaar = str(random.randint(100000000000, 999999999999))
            if not User.query.filter_by(aadhaar=aadhaar).first():
                break

        while True:
            pan = generate_random_string(5) + str(random.randint(1000, 9999)) + random.choice(string.ascii_uppercase)
            if not User.query.filter_by(pan=pan).first():
                break

        while True:
            mobile = str(random.randint(6000000000, 9999999999))
            if not User.query.filter_by(mobile=mobile).first():
                break

        email = f"user{i}@test.com"

        password = generate_password_hash("123456")

        account_number = aadhaar[:4] + pan[-4:]

        user = User(
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            dob=dob,
            aadhaar=aadhaar,
            pan=pan,
            mobile=mobile,
            email=email,
            password=password,
            account_number=account_number
        )

        users.append(user)

    db.session.bulk_save_objects(users)
    db.session.commit()

    print(f"✅ {n} new users added successfully!")


if __name__ == "__main__":
    with app.app_context():
        generate_users(400)