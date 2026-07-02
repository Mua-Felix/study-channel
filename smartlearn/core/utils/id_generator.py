import random
import string
from datetime import datetime


def generate_student_id():
    year = datetime.now().year
    rand = ''.join(random.choices(string.digits, k=5))
    return f"STU{year}{rand}"


def generate_parent_id():
    rand = ''.join(random.choices(string.digits, k=6))
    return f"PAR{rand}"


def generate_lecturer_id():
    year = datetime.now().year
    rand = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"LEC{year}{rand}"


def generate_receipt_id():
    rand = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"RCT-{rand}"


def generate_exam_code():
    rand = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"EX-{rand}"
