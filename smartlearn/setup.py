"""
SmartLearn Setup Script
Run after: python manage.py migrate
Creates sample data for Cameroon platform.
Usage: python setup.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
from apps.students.models import StudentProfile
from apps.lecturers.models import LecturerProfile
from apps.parents.models import ParentProfile, ParentChildLink
from apps.courses.models import Course, Enrollment
from apps.finance.models import FeeStructure
from apps.subscriptions.models import SubscriptionPlan
from apps.lms.models import LearningMaterial

User = get_user_model()


def create_superuser():
    print("  Creating admin user...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin', email='admin@smartlearn.cm', password='Admin@2024!',
            first_name='System', last_name='Administrator', role='admin', phone='677000000',
        )
        print("    ✅ admin / Admin@2024!")
    else:
        print("    ℹ️  Admin already exists")


def create_users():
    print("  Creating sample users...")
    users_data = [
        dict(username='felix_student', email='felix@student.cm', first_name='Felix', last_name='Mbeki',
             role='student', phone='677123456', pwd='Student@2024!'),
        dict(username='amina_student', email='amina@student.cm', first_name='Amina', last_name='Nkolo',
             role='student', phone='699234567', pwd='Student@2024!'),
        dict(username='celine_student', email='celine@student.cm', first_name='Céline', last_name='Fotso',
             role='student', phone='655987654', pwd='Student@2024!'),
        dict(username='prof_ndongo', email='ndongo@lecturer.cm', first_name='Jean-Paul', last_name='Ndongo',
             role='lecturer', phone='655345678', pwd='Lecturer@2024!'),
        dict(username='dr_biya', email='biya@lecturer.cm', first_name='Marie', last_name='Biya',
             role='lecturer', phone='677456789', pwd='Lecturer@2024!'),
        dict(username='parent_mbeki', email='parent@family.cm', first_name='Georges', last_name='Mbeki',
             role='parent', phone='699567890', pwd='Parent@2024!'),
    ]
    result = []
    for d in users_data:
        pwd = d.pop('pwd')
        if not User.objects.filter(username=d['username']).exists():
            u = User.objects.create_user(password=pwd, is_verified=True, **d)
            print(f"    ✅ {u.get_full_name()} ({u.role})")
        else:
            u = User.objects.get(username=d['username'])
            u.is_verified = True
            u.save()
            print(f"    ℹ️  {u.get_full_name()} already exists (set verified)")
    return result


def create_profiles(users):
    print("  Creating profiles...")
    profiles = {}
    for u in users:
        if u.role == 'student':
            p, _ = StudentProfile.objects.get_or_create(user=u, defaults={
                'department': 'Computer Science', 'level': ['L1','L2','L3'][hash(u.username) % 3],
            })
            profiles.setdefault('students', []).append(p)
            print(f"    ✅ Student: {p.student_id}")
        elif u.role == 'lecturer':
            p, _ = LecturerProfile.objects.get_or_create(user=u, defaults={
                'department': 'Computer Science', 'specialization': 'Software Engineering',
                'qualification': 'PhD Computer Science', 'office_hours': 'Mon-Wed 10:00-12:00',
            })
            profiles.setdefault('lecturers', []).append(p)
            print(f"    ✅ Lecturer: {p.lecturer_id}")
        elif u.role == 'parent':
            p, _ = ParentProfile.objects.get_or_create(user=u, defaults={'occupation': 'Business Owner'})
            profiles.setdefault('parents', []).append(p)
            print(f"    ✅ Parent: {p.parent_id}")
    return profiles


def create_courses(profiles):
    print("  Creating courses...")
    lecs = profiles.get('lecturers', [])
    if not lecs:
        print("    ⚠️  No lecturers, skipping.")
        return []
    l1, l2 = lecs[0], lecs[-1]
    courses_data = [
        dict(code='CS201', title='Introduction to Programming', description='Python fundamentals', lecturer=l1, credits=3, department='Computer Science', level='L1'),
        dict(code='CS301', title='Web Development', description='HTML, CSS, JS, Django', lecturer=l1, credits=4, department='Computer Science', level='L2'),
        dict(code='CS401', title='Database Systems', description='SQL, PostgreSQL, NoSQL', lecturer=l2, credits=3, department='Computer Science', level='L3'),
        dict(code='NET201', title='Computer Networks', description='TCP/IP, protocols', lecturer=l2, credits=3, department='Computer Science', level='L2'),
        dict(code='AI301', title='Artificial Intelligence', description='ML, neural networks', lecturer=l1, credits=4, department='Computer Science', level='L3'),
    ]
    result = []
    for d in courses_data:
        c, _ = Course.objects.get_or_create(code=d['code'], defaults=d)
        result.append(c)
        print(f"    ✅ {c.code} — {c.title}")
    return result


def create_enrollments(courses, profiles):
    print("  Creating enrollments...")
    for s in profiles.get('students', []):
        for c in courses[:3]:
            Enrollment.objects.get_or_create(student=s, course=c)
    print(f"    ✅ Enrolled students in first 3 courses")


def link_parent_children(profiles):
    print("  Linking parents to children...")
    parents = profiles.get('parents', [])
    students = profiles.get('students', [])
    for parent in parents:
        for i, student in enumerate(students):
            ParentChildLink.objects.get_or_create(
                parent=parent, child=student,
                defaults={'relationship': 'guardian', 'is_approved': True}
            )
        print(f"    ✅ {parent.user.get_full_name()} linked to {len(students)} children")


def create_fees():
    print("  Creating fee structures...")
    fees = [
        dict(name='Tuition Fee — L1', amount=300000, level='L1', academic_year='2024/2025'),
        dict(name='Tuition Fee — L2', amount=350000, level='L2', academic_year='2024/2025'),
        dict(name='Tuition Fee — L3', amount=400000, level='L3', academic_year='2024/2025'),
        dict(name='Registration Fee', amount=50000, level='All', academic_year='2024/2025'),
        dict(name='Exam Fee', amount=25000, level='All', academic_year='2024/2025'),
    ]
    for d in fees:
        FeeStructure.objects.get_or_create(name=d['name'], academic_year=d['academic_year'], defaults=d)
    print(f"    ✅ {len(fees)} fee structures created")


def create_plans():
    print("  Creating subscription plans...")
    plans = [
        dict(name='free', display_name='Free Plan', price_monthly=0, price_yearly=0, max_courses=2, ai_access=False, features=['2 courses', 'Basic quizzes']),
        dict(name='basic', display_name='Basic Plan', price_monthly=5000, price_yearly=50000, max_courses=10, ai_access=False, features=['10 courses', 'Quizzes', 'Grade tracking']),
        dict(name='premium', display_name='Premium Plan', price_monthly=15000, price_yearly=150000, max_courses=-1, ai_access=True, features=['Unlimited courses', 'AI Tutor', 'AI Quiz Gen', 'Progress Insights']),
        dict(name='institution', display_name='Institution Plan', price_monthly=100000, price_yearly=1000000, max_courses=-1, ai_access=True, features=['Everything in Premium', 'Custom branding', 'Dedicated support']),
    ]
    for d in plans:
        SubscriptionPlan.objects.get_or_create(name=d['name'], defaults=d)
    print(f"    ✅ {len(plans)} subscription plans created")


def create_materials(courses):
    print("  Creating sample learning materials...")
    for c in courses[:2]:
        LearningMaterial.objects.get_or_create(course=c, title='Introduction Slides', material_type='slide',
            defaults={'description': f'Overview of {c.title}', 'order': 1})
        LearningMaterial.objects.get_or_create(course=c, title='Chapter 1 Notes', material_type='pdf',
            defaults={'description': 'Core concepts', 'order': 2})
    print("    ✅ Sample materials created")


def main():
    print("\n" + "="*58)
    print("   SmartLearn Setup — Cameroon E-Learning Platform")
    print("   Database: PostgreSQL / SQLite")
    print("="*58 + "\n")

    try:
        from django.conf import settings
        db = settings.DATABASES['default']
        engine = db.get('ENGINE', '')
        if 'postgresql' in engine or 'postgres' in engine:
            host = db.get('HOST', 'localhost')
            name = db.get('NAME', 'smartlearn_db')
            print(f"  📦 Database: PostgreSQL ({name}@{host})\n")
        else:
            print(f"  📦 Database: SQLite (local)\n")
    except Exception:
        pass

    create_superuser()
    users = create_users()
    profiles = create_profiles(users)
    courses = create_courses(profiles)
    create_enrollments(courses, profiles)
    link_parent_children(profiles)
    create_fees()
    create_plans()
    create_materials(courses)

    print("\n" + "="*58)
    print("✅ Setup complete!\n")
    print("Login credentials:")
    print("  Admin    : admin / Admin@2024!")
    print("  Student  : felix_student / Student@2024!")
    print("  Lecturer : prof_ndongo / Lecturer@2024!")
    print("  Parent   : parent_mbeki / Parent@2024!")
    print("\n  Visit: http://127.0.0.1:8000")
    print("="*58 + "\n")


if __name__ == '__main__':
    main()
