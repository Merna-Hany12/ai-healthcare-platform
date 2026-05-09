<div align="center">

# 🏥 MediCore — Hospital Management Suite

**A full-stack hospital management system built with Django, powered by Groq's ultra-fast AI inference engine running Llama 3.1 8B Instant for real-time medical diagnosis assistance.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Django](https://img.shields.io/badge/Django-4.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://djangoproject.com)
[![Groq](https://img.shields.io/badge/Groq-LLM%20Inference-F55036?style=for-the-badge)](https://groq.com)
[![Llama](https://img.shields.io/badge/Llama-3.1%208B%20Instant-blueviolet?style=for-the-badge)](https://console.groq.com/docs/models)
[![uv](https://img.shields.io/badge/uv-Package%20Manager-DE5FE9?style=for-the-badge)](https://docs.astral.sh/uv)
[![License](https://img.shields.io/badge/License-Educational-green?style=for-the-badge)]()

</div>

---

## 📸 Screenshots

<br>

### 🔐 Login Page
![Login Page](screenshots/login.png)

<br>

### 📊 Dashboard
![Dashboard](screenshots/dashboard.png)

<br>

### 📅 Appointments List
![Appointments List](screenshots/appointments.png)

<br>

### ➕ Schedule Appointment
![Schedule Appointment](screenshots/appointment_create.png)

<br>

### 🤖 AI Predictions
![AI Predictions](screenshots/predictions.png)

<br>

### 🏢 Departments
![Departments](screenshots/departments.png)

<br>

### ⚙️ Django Admin Panel
![Admin Panel](screenshots/admin.png)

---

## ✨ Features

- 🔐 **Secure Authentication** — Role-based access with Django's built-in auth system
- 🏢 **Department Management** — Create and manage hospital departments
- 👨‍⚕️ **Doctor Management** — Maintain a full registry of doctors and their specializations
- 🧑‍🤝‍🧑 **Patient Management** — Complete patient records with medical history
- 📅 **Appointment Scheduling** — Book, update, and cancel appointments with file upload support
- 🤖 **AI-Powered Diagnosis** — Automatic preliminary diagnosis generation on every appointment using Groq's Llama 3.1 8B Instant at 1,000+ tokens/second
- 🖼️ **Medical Document Upload** — Attach X-rays and documents directly to appointments
- 📋 **Admin Panel** — Fully configured Django admin with search, filters, and list display
- ⚡ **Error Resilient** — AI failures are gracefully caught and logged; the system never goes down

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Django 4.2 |
| **Database** | SQLite (development) |
| **AI Inference** | Groq API — Llama 3.1 8B Instant |
| **AI Speed** | ~1,000 tokens/second |
| **Frontend** | HTML5, CSS3 (custom dark clinical theme) |
| **Fonts** | Syne (headings) + DM Sans (body) |
| **Authentication** | Django built-in authentication |
| **File Uploads** | Pillow + Django media files |
| **Environment** | python-dotenv |
| **Package Manager** | uv |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed
- A free [Groq API key](https://console.groq.com) — no credit card required

---

### 1. Clone the repository

```bash
git clone https://github.com/your-username/medicore.git
cd medicore
```

### 2. Create and activate a virtual environment

```bash
uv venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Configure environment variables

Create a `.env` file at the project root:

```env
GROQ_API_KEY="your_groq_api_key_here"
```

> 🔑 Get your free Groq API key at [console.groq.com](https://console.groq.com) — supports 14,400 requests/day on the free tier.

### 5. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open your browser and navigate to `http://127.0.0.1:8000`

---

## 📁 Project Structure

```
medicore/
├── project/                        # Django project configuration
│   ├── settings.py                 # Settings with dotenv integration
│   ├── urls.py                     # Root URL configuration + media serving
│   └── wsgi.py
│
├── prediction/                     # Core application
│   ├── templates/prediction/       # App-level templates
│   │   ├── appointment_list.html   # Appointments table with document links
│   │   ├── confirm_delete.html     # Delete confirmation page
│   │   ├── dashboard.html          # Main dashboard
│   │   ├── department_list.html    # Departments grid
│   │   ├── doctor_list.html        # Doctors table
│   │   ├── form.html               # Generic reusable create/update form
│   │   ├── patient_list.html       # Patients table
│   │   └── prediction_list.html    # AI predictions table
│   ├── migrations/
│   ├── models.py                   # Department, Doctor, Patient, Appointment, AIPrediction
│   ├── views.py                    # All views including Groq AI pipeline
│   ├── forms.py                    # AppointmentForm with custom validation
│   ├── urls.py                     # Application URL routes
│   └── admin.py                    # Admin panel with list_display & list_filter
│
├── templates/                      # Project-level templates
│   ├── base.html                   # Shared layout — sidebar + topbar
│   └── registration/
│       └── login.html              # Standalone login page
│
├── static/css/
│   ├── dashboard.css               # Dark clinical dashboard theme
│   └── login.css                   # Login page styles
│
├── screenshots/                    # App screenshots for this README
├── media/records/                  # Uploaded patient documents (gitignored)
├── .env                            # Secret keys — NEVER commit this
├── .gitignore
├── pyproject.toml                  # Project dependencies (uv)
├── uv.lock                         # Locked dependency versions
└── manage.py
```

---

## 🤖 AI Pipeline — How It Works

When a receptionist schedules a new appointment, MediCore automatically triggers the AI pipeline:

```
Patient submits symptoms
        │
        ▼
AppointmentForm validates input
(reason must be ≥ 10 characters)
        │
        ▼
Appointment saved to database
(commit=False → then save)
        │
        ▼
Groq API called with patient's reason
(Llama 3.1 8B Instant — ~1,000 t/s)
        │
   ┌────┴────┐
SUCCESS     FAILED
   │            │
   ▼            ▼
AIPrediction  AIPrediction
status=       status=
"SUCCESS"     "FAILED"
diagnosis     error_message
stored        stored
        │
        ▼
User redirected to appointments list
(never crashes regardless of AI result)
```

The AI response includes:
- Most likely possible conditions based on symptoms
- A 2–3 sentence preliminary assessment
- Emergency warning signs if relevant
- A clear recommendation to consult a qualified doctor

---

## 🔐 Security

| Practice | Implementation |
|---|---|
| Secret key protection | Stored in `.env`, loaded via `python-dotenv` |
| API key protection | Stored in `.env`, never hardcoded |
| Git protection | `.env` and `media/` listed in `.gitignore` |
| Media file serving | Only active when `DEBUG=True` |
| View protection | All views require authentication via `@login_required` |
| Input validation | `clean_reason()` enforces minimum 10 characters |
| 404 handling | `get_object_or_404` used throughout all views |
| AI error handling | Full `try...except` wrapping with error logging |

---

## 🛠️ Admin Panel

Access the Django admin panel at `http://127.0.0.1:8000/admin/` using your superuser credentials.

| Model | Features |
|---|---|
| **Department** | List, search, add, edit, delete |
| **Doctor** | List, search, add, edit, delete |
| **Patient** | List, search, add, edit, delete |
| **Appointment** | `list_display`, `list_filter` by status/doctor/date, search by patient & doctor name |
| **AIPrediction** | `list_display`, `list_filter` by status/model, search by diagnosis & patient name |

---

## 📦 Dependencies

Core packages used in this project:

```
django
pillow
python-dotenv
groq
```

To add a new package:

```bash
uv add <package-name>
```

---

## 📝 License

This project was built for educational purposes as part of a Django course at ITI.

