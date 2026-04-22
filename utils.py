from datetime import datetime

def calculate_age(dob):
    today = datetime.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def generate_account_number(aadhaar, pan):
    first_part = aadhaar[:4]
    last_part = pan[-4:].upper()
    return first_part + last_part