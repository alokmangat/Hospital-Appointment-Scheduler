# 🏥 Hospital Appointment Scheduler

A production-ready web application for scheduling hospital doctor appointments fairly and efficiently using a **minimum-load balancing algorithm**.

**Live URL:** `https://hospital-appointment-scheduler.onrender.com` *(replace after deployment)*  
**GitHub Repo:** [https://github.com/alokmangat/Hospital-Appointment-Scheduler](https://github.com/alokmangat/Hospital-Appointment-Scheduler)

---

## 📋 Project Overview

The Hospital Appointment Scheduler automates doctor assignment by:
- Maintaining a registry of doctors with their specializations and daily capacity
- Automatically selecting the **least-busy available doctor** for a given specialization
- Rejecting bookings when all doctors in a specialization are fully booked

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python 3.10+) |
| Database | PostgreSQL (Render managed) |
| ORM | SQLAlchemy 2.0 |
| Frontend | Jinja2 Templates + Tailwind CSS CDN |
| Server | Uvicorn (ASGI) |
| Deployment | Render (single full-stack deployment) |

---

## 📁 Project Structure

```
hospital/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── models.py            # SQLAlchemy Doctor model
│   ├── database.py          # DB engine + session factory
│   └── routes/
│       ├── __init__.py
│       ├── doctors.py       # POST /doctors/add, GET /doctors
│       └── appointments.py  # POST /appointments/book, GET /appointments/book
│   └── templates/
│       ├── base.html        # Base layout with nav
│       ├── add_doctor.html  # Add doctor form
│       ├── doctors.html     # Doctors listing table
│       └── book_appointment.html  # Booking form + result panel
├── requirements.txt
├── render.yaml
└── README.md
```

---

## ⚙️ Local Setup Instructions

### Prerequisites
- Python 3.10+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/alokmangat/Hospital-Appointment-Scheduler.git
cd Hospital-Appointment-Scheduler
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment (optional for local SQLite)
```bash
# No config needed for local dev – uses SQLite automatically
# For PostgreSQL locally:
set DATABASE_URL=postgresql://user:password@localhost:5432/hospital_scheduler
```

### 5. Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Open in browser
```
http://localhost:8000
```

---

## 🚀 Deployment on Render

### Step 1 – Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: Hospital Appointment Scheduler"
git remote add origin https://github.com/alokmangat/Hospital-Appointment-Scheduler.git
git push -u origin main
```

### Step 2 – Create Render Account
Go to [https://render.com](https://render.com) and sign up / log in.

### Step 3 – Deploy using Blueprints (render.yaml)
1. Click **"New +"** → **"Blueprint"**
2. Connect your GitHub account
3. Select `Hospital-Appointment-Scheduler` repository
4. Render will auto-detect `render.yaml` and create:
   - **Web Service** (FastAPI app)
   - **PostgreSQL Database** (free tier)
5. Click **"Apply"**

### Step 4 – Verify Deployment
- Wait ~3-5 minutes for build to complete
- Click the generated URL (e.g. `https://hospital-appointment-scheduler.onrender.com`)
- The app will auto-create database tables on first startup

### Environment Variables (auto-configured via render.yaml)
| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string (set by Render automatically) |

---

## 📡 API Documentation

### Doctors

#### `GET /doctors`
View all registered doctors with their current appointment status.

**Response:** HTML page with doctor table

---

#### `GET /doctors/add`
Display the add doctor form.

---

#### `POST /doctors/add`
Register a new doctor.

**Form Body:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `doctorId` | string | ✅ | Unique doctor identifier |
| `specialization` | string | ✅ | Medical specialization |
| `maxDailyPatients` | integer | ✅ | Max appointments per day (> 0) |

**Success:** Reloads page with success alert  
**Error:** Reloads page with error message (duplicate ID, invalid input, etc.)

---

### Appointments

#### `GET /appointments/book`
Display the appointment booking form.

---

#### `POST /appointments/book`
Book an appointment using smart allocation.

**Form Body:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `specialization` | string | ✅ | Required medical specialization |

**Algorithm:**
1. Find all doctors matching the specialization
2. Filter where `currentAppointments < maxDailyPatients`
3. Select doctor with **minimum** `currentAppointments`
4. Increment their `currentAppointments` count
5. Return confirmation with assigned `doctorId`

**Success Response:** Confirmation panel with:
- Assigned Doctor ID
- Specialization
- Current slot number
- Capacity progress bar

**Error Responses:**
- `"No doctors found for specialization: '...'"` – No doctor with that specialization
- `"All doctors are fully booked for this specialization."` – All matching doctors at max capacity

---

## 🔒 Error Handling

| Scenario | Handling |
|----------|----------|
| Empty form fields | Server-side validation with error message |
| Invalid number (maxDailyPatients) | Caught, user-friendly error shown |
| Duplicate doctorId | IntegrityError caught, duplicate message shown |
| No doctors for specialization | Clear user message returned |
| All doctors full | `"All doctors are fully booked..."` message |
| Database errors | Exception caught, generic error message shown |

---

## 📸 Screenshots

> Add screenshots after deployment to this section.

---

## 🎬 Demo Video Script (2 Minutes)

**[0:00 – 0:10]** Opening  
> "This is the Hospital Appointment Scheduler – a FastAPI-powered web app that fairly distributes doctor appointments using a minimum-load algorithm."

**[0:10 – 0:30]** Add Doctors  
> Open the **Add Doctor** page. Fill in Doctor ID `DOC-001`, Specialization `Cardiology`, Max Daily Patients `3`. Submit. Repeat for `DOC-002` (Cardiology, 3) and `DOC-003` (Orthopedics, 2).

**[0:30 – 0:45]** View Doctor List  
> Navigate to **All Doctors**. Show the table with Doctor IDs, specializations, capacity bars, and Available/Full badges. Point out the stats cards at the top.

**[0:45 – 1:15]** Booking Appointments  
> Open **Book Appointment**. Select `Cardiology`. Submit. Show that system assigned `DOC-001` (0 appointments). Book again – system assigns `DOC-002` (fair load). Book a 3rd – assigned `DOC-001` (now 1 vs 1, tie-breaks to first). 

**[1:15 – 1:40]** All Doctors Full  
> Book until both Cardiology doctors are full. Show the `"All doctors are fully booked for this specialization."` error message.

**[1:40 – 2:00]** Closing  
> Show the Doctors page with all full badges. Mention tech stack: FastAPI, PostgreSQL, SQLAlchemy, Jinja2, Tailwind.

---

## 💾 Git Commit Plan

```bash
# Commit 1 – Project foundation
git add app/database.py app/models.py app/__init__.py requirements.txt render.yaml
git commit -m "feat: setup project structure, SQLAlchemy models and DB connection"

# Commit 2 – Backend routes
git add app/routes/ app/main.py
git commit -m "feat: add doctors and appointments routes with booking algorithm"

# Commit 3 – Frontend templates + docs
git add app/templates/ README.md
git commit -m "feat: add hospital-themed Jinja2 templates with Tailwind CSS"
```

---

## 🏗 Local Development Notes

- SQLite is used automatically when `DATABASE_URL` is not set — great for quick local testing
- Tables are auto-created on app startup via `Base.metadata.create_all(bind=engine)`
- The app uses `python-multipart` for form submission support in FastAPI

---

*Built with ❤️ using FastAPI, PostgreSQL, and Tailwind CSS*
