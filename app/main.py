from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse

from app.database import engine, Base
from app.routes import doctors, appointments

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hospital Appointment Scheduler",
    description="Fairly allocates doctor appointments using minimum-load balancing.",
    version="1.0.0"
)

# Include routers
app.include_router(doctors.router)
app.include_router(appointments.router)

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return RedirectResponse(url="/doctors")
