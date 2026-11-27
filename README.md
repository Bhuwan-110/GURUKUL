# GuRuKuL शिक्षा — Bilingual Educational & Examination Platform

**GuRuKuL शिक्षा** is a modern, full-stack educational SaaS platform developed with Django, HTML5/CSS3, vanilla JavaScript, Bootstrap 5, Lucide Icons, Chart.js, and PDF.js.

Designed primarily for the Nepalese educational landscape (SEE / Grade 10, +2 Science & Management, IOE Engineering Entrance, and Loksewa Aayog examinations), the platform offers a dual-language system (Nepali default with seamless English localization), persistent Dark/Light modes with zero theme flash, and real-time timed examination assessments with instant question-by-question scoring and analytics.

---

## 🎨 UI/UX Design System & Brand Palette

- **Primary Navy:** `#102A56`
- **Royal Blue:** `#2563EB`
- **Accent Gold:** `#F5B942`
- **Light Background:** `#F7F9FC`
- **Dark Background:** `#111827`
- **Primary Text:** `#172033`
- **Secondary Text:** `#64748B`

### Typography
- **Nepali:** Noto Sans Devanagari
- **English:** Inter

---

## 🚀 Key Modules & Architecture

1. **`accounts` (Authentication & Role-Based Access)**
   - Custom User model (`AbstractUser`) supporting `Student`, `Instructor`, and `Administrator` roles.
   - Profile management, student ID attribution, theme preference, and language preference.
   - Secure login, registration, and logout flows.

2. **`courses` (Curriculum & Study Material Management)**
   - Categorized courses (SEE, +2 Science, IOE Entrance, Loksewa Aayog).
   - Structured curriculum breakdown: Course ➔ Subjects ➔ Chapters ➔ Study Materials.
   - In-browser study viewer supporting PDF.js document reading, video lectures, and digital summaries.
   - Course enrollment and progress tracking.

3. **`examinations` (Real-Time Online Examination Engine)**
   - Practice quizzes, mock tests, and term examinations.
   - Real-time countdown timer with automatic submission on expiration.
   - Question navigation palette with answered, unanswered, and flagged status indicators.
   - Automated scoring engine supporting negative marking and pass/fail determination.
   - Detailed result review breakdown: student choice, correct answer, score awarded, and comprehensive explanation.

4. **`analytics` (Dashboards & Chart.js Integration)**
   - Role-specific dashboard displaying enrolled courses, completed exams, average score, and pass rate.
   - Real-time Chart.js progress graph comparing score progression over time.
   - Bilingual announcement and examination routine notice board.

5. **`core` (Localization & Design System Foundation)**
   - Nepali as default language (`ne`), with instantaneous English switcher (`en`).
   - Bidirectional session and cookie persistence with dynamic database content fallback.
   - Theme toggle engine with zero flash on initial load.

---

## 🔑 Default Seed Credentials

| Role | Username | Password | Notes |
|---|---|---|---|
| **Administrator** | `admin` | `admin123` | Full Django admin access |
| **Instructor** | `ram_sharma` | `instructor123` | Course & Exam Author |
| **Student** | `roshan_student` | `student123` | Enrolled with test history |

---

## 🛠️ Setup & Running Instructions

1. **Install Dependencies**
   Ensure Python 3.10+ and Django are available:
   ```bash
   pip install django dj-database-url whitenoise pillow
   ```

2. **Apply Database Migrations**
   ```bash
   python manage.py migrate
   ```

3. **Compile Translation Catalogs**
   ```bash
   python compile_translations.py
   ```

4. **Populate Authentic Seed Data**
   ```bash
   python seed_gurukul_data.py
   ```

5. **Run the Development Server**
   ```bash
   python manage.py runserver
   ```
   Open your browser at `http://127.0.0.1:8000/`.

6. **Execute Automated Test Suite**
   ```bash
   python manage.py test
   ```
