from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Doctor

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/appointments/book", response_class=HTMLResponse)
def book_form(request: Request, db: Session = Depends(get_db)):
    # Get unique specializations for dropdown
    specializations = [
        row.specialization
        for row in db.query(Doctor.specialization).distinct().all()
    ]
    return templates.TemplateResponse(
        "book_appointment.html",
        {"request": request, "specializations": specializations, "result": None, "error": None}
    )


@router.post("/appointments/book", response_class=HTMLResponse)
def book_appointment(
    request: Request,
    specialization: str = Form(...),
    db: Session = Depends(get_db)
):
    specialization = specialization.strip()

    if not specialization:
        specializations = [
            row.specialization
            for row in db.query(Doctor.specialization).distinct().all()
        ]
        return templates.TemplateResponse(
            "book_appointment.html",
            {"request": request, "specializations": specializations,
             "result": None, "error": "Please select a specialization."}
        )

    # BookAppointment logic
    # Step 1: Find doctors matching specialization
    matching_doctors = (
        db.query(Doctor)
        .filter(Doctor.specialization == specialization)
        .all()
    )

    if not matching_doctors:
        specializations = [
            row.specialization
            for row in db.query(Doctor.specialization).distinct().all()
        ]
        return templates.TemplateResponse(
            "book_appointment.html",
            {"request": request, "specializations": specializations,
             "result": None,
             "error": f"No doctors found for specialization: '{specialization}'."}
        )

    # Step 2: Filter available doctors
    available_doctors = [
        d for d in matching_doctors
        if d.currentAppointments < d.maxDailyPatients
    ]

    if not available_doctors:
        specializations = [
            row.specialization
            for row in db.query(Doctor.specialization).distinct().all()
        ]
        return templates.TemplateResponse(
            "book_appointment.html",
            {"request": request, "specializations": specializations,
             "result": None,
             "error": "All doctors are fully booked for this specialization."}
        )

    # Step 3: Select doctor with MINIMUM currentAppointments
    selected_doctor = min(available_doctors, key=lambda d: d.currentAppointments)

    # Step 4: Increment appointment count
    selected_doctor.currentAppointments += 1
    try:
        db.commit()
        db.refresh(selected_doctor)
    except Exception as e:
        db.rollback()
        specializations = [
            row.specialization
            for row in db.query(Doctor.specialization).distinct().all()
        ]
        return templates.TemplateResponse(
            "book_appointment.html",
            {"request": request, "specializations": specializations,
             "result": None,
             "error": f"Database error while booking: {str(e)}"}
        )

    specializations = [
        row.specialization
        for row in db.query(Doctor.specialization).distinct().all()
    ]
    return templates.TemplateResponse(
        "book_appointment.html",
        {
            "request": request,
            "specializations": specializations,
            "result": {
                "doctorId": selected_doctor.doctorId,
                "specialization": selected_doctor.specialization,
                "currentAppointments": selected_doctor.currentAppointments,
                "maxDailyPatients": selected_doctor.maxDailyPatients,
            },
            "error": None
        }
    )
