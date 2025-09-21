from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

# Import your modules
from app import models, schemas, crud
from app.database import engine, get_db, create_tables

# Create all tables (if they don't exist)
create_tables()

# Initialize FastAPI
app = FastAPI(title="Patient Appointment API")

# ===============================
# Welcome & Health Check
# ===============================
@app.get("/")
def welcome():
    return {"message": "Welcome to the Patient Appointment API!"}

@app.get("/health")
def health_check():
    return {"status": "OK"}

# ===============================
# Patients Endpoints
# ===============================
@app.post("/patients/", response_model=schemas.Patient)
def create_patient(patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    existing = crud.get_patient_by_email(db, patient.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_patient(db, patient)

@app.get("/patients/{patient_id}", response_model=schemas.Patient)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    db_patient = crud.get_patient(db, patient_id)
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return db_patient

@app.get("/patients/", response_model=list[schemas.Patient])
def get_patients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_patients(db, skip, limit)

# ===============================
# Doctors Endpoints
# ===============================
@app.post("/doctors/", response_model=schemas.Doctor)
def create_doctor(doctor: schemas.DoctorCreate, db: Session = Depends(get_db)):
    existing = crud.get_doctor_by_email(db, doctor.email)
    if existing:
        raise HTTPException(status_code=400, detail="Doctor email already registered")
    return crud.create_doctor(db, doctor)

@app.get("/doctors/{doctor_id}", response_model=schemas.Doctor)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    db_doctor = crud.get_doctor(db, doctor_id)
    if not db_doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return db_doctor

@app.get("/doctors/", response_model=list[schemas.Doctor])
def get_doctors(skip: int = 0, limit: int = 100, specialization: str = None, db: Session = Depends(get_db)):
    return crud.get_doctors(db, skip, limit, specialization)

# ===============================
# Appointments Endpoints
# ===============================
@app.post("/appointments/", response_model=schemas.Appointment)
def create_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_appointment(db, appointment)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/appointments/{appointment_id}", response_model=schemas.Appointment)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    db_appointment = crud.get_appointment(db, appointment_id)
    if not db_appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return db_appointment

@app.get("/appointments/", response_model=list[schemas.Appointment])
def get_appointments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db),
                     patient_id: int = None, doctor_id: int = None, status: str = None):
    return crud.get_appointments(db, skip, limit, patient_id, doctor_id, status)
