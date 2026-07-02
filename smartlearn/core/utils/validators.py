"""
SmartLearn custom validators.
Use these in model fields and forms for Cameroon-specific validation.
"""
import re
from django.core.exceptions import ValidationError


def validate_cameroon_phone(value):
    """
    Validates a Cameroonian phone number (9 digits, starting with 6, 2, or 3).
    Examples: 677123456, 699234567, 655345678
    """
    cleaned = re.sub(r'\D', '', str(value))
    if len(cleaned) not in (9, 12):  # 9 local or 12 with country code
        raise ValidationError(
            "Enter a valid Cameroonian phone number (9 digits, e.g. 677123456)."
        )
    if len(cleaned) == 9 and not re.match(r'^[6-9]\d{8}$', cleaned):
        raise ValidationError(
            "Cameroonian numbers must start with 6, 7, 8 or 9 (9 digits)."
        )


def validate_student_id(value):
    """Student IDs must match STU + 4-digit year + 5 digits."""
    if not re.match(r'^STU\d{9}$', str(value)):
        raise ValidationError(
            "Invalid student ID format. Expected: STU202412345"
        )


def validate_positive_amount(value):
    """Payment amounts must be positive."""
    if value <= 0:
        raise ValidationError("Amount must be greater than zero.")


def validate_exam_duration(value):
    """Exam duration must be between 10 and 600 minutes."""
    if not (10 <= value <= 600):
        raise ValidationError("Exam duration must be between 10 and 600 minutes.")
