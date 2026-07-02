# SmartLearn — Cameroon E-Learning Platform 🎓

A comprehensive Django-based e-learning platform built for Cameroon, with AI tutoring,
MTN/Orange Money payments, PostgreSQL, and a full Family Dashboard for parents.

---

## 🚀 Quick Start (Windows)

### Step 1 — Set up PostgreSQL
```
Double-click: setup_postgres.bat
```
This creates the database, user, and grants permissions automatically.

### Step 2 — Configure .env
Open `.env` and verify:
```env
DATABASE_URL=postgres://smartlearn_user:smartlearn_pass@localhost:5432/smartlearn_db
ANTHROPIC_API_KEY=your_key_here        # from console.anthropic.com
FLUTTERWAVE_PUBLIC_KEY=your_key        # from dashboard.flutterwave.com
FLUTTERWAVE_SECRET_KEY=your_secret
```

### Step 3 — Launch
```
Double-click: start.bat
```
Open: **http://127.0.0.1:8000**

---

## 🔑 Default Login Credentials

| Role     | Username       | Password        |
|----------|----------------|-----------------|
| Admin    | admin          | Admin@2024!     |
| Student  | felix_student  | Student@2024!   |
| Lecturer | prof_ndongo    | Lecturer@2024!  |
| Parent   | parent_mbeki   | Parent@2024!    |

---

## 👨‍👩‍👧‍👦 Family Dashboard

Parents with multiple children from **different levels or departments** can monitor
all children from a **single account**:

- **Family Overview** — Status cards for each child (Excellent / Good / Needs Attention)
- **Per-Child Full Report** — 6-tab deep-dive: Overview, Grades, Attendance,
  Assignments, Exams, Quizzes
- **Multi-Child Linking** — Add children by student ID, specify relationship type
- **Alert System** — Instant flags for overdue assignments and low attendance
- **School Messages** — Communication channel between parents and institution

URL: `/parents/family/`

---

## 🤖 AI Features (Claude API)

1. **AI Tutor** — Personalized tutoring chat per course
2. **Quiz Generator** — Auto-generate MCQ quizzes from any topic
3. **Progress Insights** — AI analysis of student performance data
4. **AI Grading** — Automated feedback on submissions (0–20 scale)

---

## 🗄️ Database

| Mode        | Config                                      |
|-------------|---------------------------------------------|
| PostgreSQL  | Set `DATABASE_URL` in `.env` → auto-detected |
| SQLite      | Leave `DATABASE_URL` blank → fallback        |

**PostgreSQL is recommended** for production and team use.

---

## 💳 Payments (FCFA)
- MTN Mobile Money & Orange Money via Flutterwave
- Automatic receipt generation
- Phone number validation with +237 Cameroonian prefix

---

## 📱 Grading Scale (Cameroon)
| Grade | Score | Label          |
|-------|-------|----------------|
| A     | 16–20 | Excellent      |
| B     | 14–15 | Good           |
| C     | 12–13 | Average        |
| D     | 10–11 | Below Average  |
| F     | 0–9   | Fail           |

**Weighted:** 30% Assignments + 50% Exams + 20% Attendance

---

## 🏗️ Project Structure

```
smartlearn/
├── config/           Django settings, URLs, Celery, ASGI/WSGI
├── core/             Shared utilities, constants, ID generators
├── apps/
│   ├── accounts/     Custom user model (+237 phone, roles)
│   ├── students/     Student profiles + auto student IDs
│   ├── parents/      Family dashboard, child linking
│   ├── lecturers/    Lecturer profiles
│   ├── courses/      Course catalogue, enrollment
│   ├── attendance/   Session-based attendance tracking
│   ├── assignments/  Create/submit/grade assignments
│   ├── examinations/ Exam scheduling, results
│   ├── grading/      Weighted grade reports
│   ├── lms/          Materials, quizzes, progress
│   ├── finance/      MTN/Orange MoMo via Flutterwave
│   ├── subscriptions/ Subscription plans (FCFA)
│   ├── notifications/ In-app notifications
│   ├── analytics/    Platform analytics
│   ├── ai_assistant/ 4 Claude AI features
│   └── administration/ Role-based dashboards
├── templates/        All HTML templates
├── static/           CSS, JS, images
├── .env              Configuration (fill before running)
├── start.bat         Windows one-click launcher
└── setup_postgres.bat PostgreSQL database creator
```

---

## 🛠️ Tech Stack
- **Backend:** Django 4.2, Python 3.10+
- **Database:** PostgreSQL (psycopg2) + SQLite fallback
- **AI:** Anthropic Claude API (claude-sonnet-4-6)
- **Payments:** Flutterwave (XAF / FCFA)
- **Frontend:** Bootstrap 5.3, Font Awesome 6, Inter font
- **Static:** WhiteNoise
- **Async:** Celery + Redis (optional)
