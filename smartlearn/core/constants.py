ROLE_ADMIN = 'admin'
ROLE_STUDENT = 'student'
ROLE_LECTURER = 'lecturer'
ROLE_PARENT = 'parent'

USER_ROLES = [
    (ROLE_ADMIN, 'Administrator'),
    (ROLE_STUDENT, 'Student'),
    (ROLE_LECTURER, 'Lecturer'),
    (ROLE_PARENT, 'Parent'),
]

PAYMENT_STATUS = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
    ('failed', 'Failed'),
    ('refunded', 'Refunded'),
]

PAYMENT_METHODS = [
    ('mtn_momo', 'MTN Mobile Money'),
    ('orange_money', 'Orange Money'),
    ('flutterwave', 'Flutterwave'),
    ('bank', 'Bank Transfer'),
    ('cash', 'Cash'),
]

GRADE_CHOICES = [
    ('A', 'A - Excellent (16-20)'),
    ('B', 'B - Good (14-15)'),
    ('C', 'C - Average (12-13)'),
    ('D', 'D - Below Average (10-11)'),
    ('F', 'F - Fail (0-9)'),
]

SUBSCRIPTION_PLANS = [
    ('free', 'Free'),
    ('basic', 'Basic'),
    ('premium', 'Premium'),
    ('institution', 'Institution'),
]

CAMEROON_REGIONS = [
    ('adamawa', 'Adamaoua'),
    ('centre', 'Centre'),
    ('east', 'Est'),
    ('far_north', 'Extrême-Nord'),
    ('littoral', 'Littoral'),
    ('north', 'Nord'),
    ('northwest', 'Nord-Ouest'),
    ('south', 'Sud'),
    ('southwest', 'Sud-Ouest'),
    ('west', 'Ouest'),
]
