from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Doctor

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/doctors", response_class=HTMLResponse)
def list_doctors(request: Request, db: Session = Depends(get_db), deleted: str = None, error: str = None):
    doctors = db.query(Doctor).all()
    available_count = sum(1 for d in doctors if d.currentAppointments < d.maxDailyPatients)
    total_appointments = sum(d.currentAppointments for d in doctors)
    specializations = len(set(d.specialization for d in doctors))
    return templates.TemplateResponse(
        "doctors.html",
        {
            "request": request,
            "doctors": doctors,
            "available_count": available_count,
            "total_appointments": total_appointments,
            "specialization_count": specializations,
            "deleted": deleted,
            "error": error,
        }
    )


@router.get("/doctors/add", response_class=HTMLResponse)
def add_doctor_form(request: Request):
    return templates.TemplateResponse(
        "add_doctor.html",
        {"request": request, "error": None, "success": None}
    )


@router.post("/doctors/add", response_class=HTMLResponse)
def add_doctor(
    request: Request,
    doctorId: str = Form(...),
    specialization: str = Form(...),
    maxDailyPatients: str = Form(...),
    db: Session = Depends(get_db)
):
    # Validate input
    doctorId = doctorId.strip()
    specialization = specialization.strip()

    if not doctorId or not specialization:
        return templates.TemplateResponse(
            "add_doctor.html",
            {"request": request, "error": "All fields are required.", "success": None}
        )

    try:
        max_patients = int(maxDailyPatients)
        if max_patients <= 0:
            raise ValueError
    except ValueError:
        return templates.TemplateResponse(
            "add_doctor.html",
            {"request": request, "error": "Max Daily Patients must be a positive integer.", "success": None}
        )

    # Explicit uniqueness check before insert
    existing = db.query(Doctor).filter(Doctor.doctorId == doctorId).first()
    if existing:
        return templates.TemplateResponse(
            "add_doctor.html",
            {"request": request, "error": f"Doctor ID '{doctorId}' already exists. Please use a unique ID.", "success": None}
        )

    new_doctor = Doctor(
        doctorId=doctorId,
        specialization=specialization,
        maxDailyPatients=max_patients,
        currentAppointments=0
    )

    try:
        db.add(new_doctor)
        db.commit()
        db.refresh(new_doctor)
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(
            "add_doctor.html",
            {"request": request, "error": f"Doctor ID '{doctorId}' already exists.", "success": None}
        )
    except Exception as e:
        db.rollback()
        return templates.TemplateResponse(
            "add_doctor.html",
            {"request": request, "error": f"Database error: {str(e)}", "success": None}
        )

    return templates.TemplateResponse(
        "add_doctor.html",
        {"request": request, "error": None, "success": f"Doctor '{doctorId}' added successfully!"}
    )


@router.post("/doctors/delete/{doctor_id}", response_class=HTMLResponse)
def delete_doctor(doctor_id: str, request: Request, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.doctorId == doctor_id).first()
    if not doctor:
        return RedirectResponse(url="/doctors?error=Doctor+not+found", status_code=303)
    db.delete(doctor)
    db.commit()
    return RedirectResponse(url=f"/doctors?deleted={doctor_id}", status_code=303)
