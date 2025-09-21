from typing import List, Optional
from datetime import date, time
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from app import models, schemas


# -----------------------
# Patient CRUD
# -----------------------
def create_patient(db: Session, patient: schemas.PatientCreate) -> models.Patient:
    existing = db.query(models.Patient).filter(models.Patient.email == patient.email).first()
    if existing:
        raise ValueError("Email already exists")
    db_patient = models.Patient(**patient.model_dump())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def get_patient(db: Session, patient_id: int) -> Optional[models.Patient]:
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()


def get_patient_by_email(db: Session, email: str) -> Optional[models.Patient]:
    return db.query(models.Patient).filter(models.Patient.email == email).first()


def get_patients(db: Session, skip: int = 0, limit: int = 10) -> List[models.Patient]:
    return db.query(models.Patient).offset(skip).limit(limit).all()


def update_patient(db: Session, patient_id: int, patient_update: schemas.PatientUpdate) -> Optional[models.Patient]:
    db_patient = get_patient(db, patient_id)
    if not db_patient:
        return None
    update_data = patient_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_patient, field, value)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def delete_patient(db: Session, patient_id: int) -> Optional[models.Patient]:
    db_patient = get_patient(db, patient_id)
    if db_patient:
        db.delete(db_patient)
        db.commit()
        return db_patient
    return None


def get_patient_with_appointments(db: Session, patient_id: int) -> Optional[models.Patient]:
    return (
        db.query(models.Patient)
        .options(joinedload(models.Patient.appointments).joinedload(models.Appointment.doctor))
        .filter(models.Patient.id == patient_id)
        .first()
    )


# -----------------------
# Doctor CRUD
# -----------------------
def create_doctor(db: Session, doctor: schemas.DoctorCreate) -> models.Doctor:
    if db.query(models.Doctor).filter(models.Doctor.email == doctor.email).first():
        raise ValueError("Email already exists")
    if db.query(models.Doctor).filter(models.Doctor.license_number == doctor.license_number).first():
        raise ValueError("License number already exists")

    db_doctor = models.Doctor(**doctor.model_dump())
    db.add(db_doctor)
    db.commit()
    db.refresh(db_doctor)
    return db_doctor


def get_doctor(db: Session, doctor_id: int) -> Optional[models.Doctor]:
    return db.query(models.Doctor).filter(models.Doctor.id == doctor_id).first()


def get_doctor_by_email(db: Session, email: str) -> Optional[models.Doctor]:
    return db.query(models.Doctor).filter(models.Doctor.email == email).first()


def get_doctor_by_license(db: Session, license_number: str) -> Optional[models.Doctor]:
    return db.query(models.Doctor).filter(models.Doctor.license_number == license_number).first()


def get_doctors(db: Session, skip: int = 0, limit: int = 10, specialization: Optional[str] = None) -> List[models.Doctor]:
    query = db.query(models.Doctor)
    if specialization:
        query = query.filter(models.Doctor.specialization.ilike(f"%{specialization}%"))
    return query.offset(skip).limit(limit).all()


def update_doctor(db: Session, doctor_id: int, doctor_update: schemas.DoctorUpdate) -> Optional[models.Doctor]:
    db_doctor = get_doctor(db, doctor_id)
    if not db_doctor:
        return None

    update_data = doctor_update.model_dump(exclude_unset=True)
    # Protect uniqueness when updating license/email
    if "email" in update_data:
        existing = get_doctor_by_email(db, update_data["email"])
        if existing and existing.id != doctor_id:
            raise ValueError("Email already exists")
    if "license_number" in update_data:
        existing = get_doctor_by_license(db, update_data["license_number"])
        if existing and existing.id != doctor_id:
            raise ValueError("License number already exists")

    for field, value in update_data.items():
        setattr(db_doctor, field, value)
    db.commit()
    db.refresh(db_doctor)
    return db_doctor


def delete_doctor(db: Session, doctor_id: int) -> Optional[models.Doctor]:
    db_doctor = get_doctor(db, doctor_id)
    if db_doctor:
        db.delete(db_doctor)
        db.commit()
        return db_doctor
    return None


def get_doctor_with_appointments(db: Session, doctor_id: int) -> Optional[models.Doctor]:
    return (
        db.query(models.Doctor)
        .options(joinedload(models.Doctor.appointments).joinedload(models.Appointment.patient))
        .filter(models.Doctor.id == doctor_id)
        .first()
    )


# -----------------------
# Appointment CRUD
# -----------------------
def _doctor_conflict_exists(db: Session, doctor_id: int, appointment_date: date, appointment_time: time, exclude_appointment_id: Optional[int] = None) -> bool:
    q = db.query(models.Appointment).filter(
        and_(
            models.Appointment.doctor_id == doctor_id,
            models.Appointment.appointment_date == appointment_date,
            models.Appointment.appointment_time == appointment_time,
            models.Appointment.status == models.Appointment.status.type.python_type.scheduled if hasattr(models.Appointment.status, "type") else models.Appointment.status == "scheduled"  # fallback
        )
    )
    if exclude_appointment_id:
        q = q.filter(models.Appointment.id != exclude_appointment_id)
    return db.query(q.exists()).scalar()


def create_appointment(db: Session, appointment: schemas.AppointmentCreate) -> models.Appointment:
    # Validate foreign keys
    if not get_patient(db, appointment.patient_id):
        raise ValueError("Patient not found")
    if not get_doctor(db, appointment.doctor_id):
        raise ValueError("Doctor not found")

    # Scheduling conflict
    if _doctor_conflict_exists(db, appointment.doctor_id, appointment.appointment_date, appointment.appointment_time):
        raise ValueError("Doctor is not available at this time")

    db_appointment = models.Appointment(**appointment.model_dump())
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment


def get_appointment(db: Session, appointment_id: int) -> Optional[models.Appointment]:
    return (
        db.query(models.Appointment)
        .options(joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor))
        .filter(models.Appointment.id == appointment_id)
        .first()
    )


def get_appointments(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    patient_id: Optional[int] = None,
    doctor_id: Optional[int] = None,
    status: Optional[str] = None,
    appointment_date: Optional[date] = None,
) -> List[models.Appointment]:
    query = db.query(models.Appointment).options(joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor))
    if patient_id:
        query = query.filter(models.Appointment.patient_id == patient_id)
    if doctor_id:
        query = query.filter(models.Appointment.doctor_id == doctor_id)
    if status:
        # Accept either enum or string
        try:
            query = query.filter(models.Appointment.status == models.Appointment.status.type.python_type(status))
        except Exception:
            query = query.filter(models.Appointment.status == status)
    if appointment_date:
        query = query.filter(models.Appointment.appointment_date == appointment_date)

    return query.offset(skip).limit(limit).all()


def update_appointment(db: Session, appointment_id: int, appointment_update: schemas.AppointmentUpdate) -> Optional[models.Appointment]:
    db_appointment = get_appointment(db, appointment_id)
    if not db_appointment:
        return None

    update_data = appointment_update.model_dump(exclude_unset=True)

    # If changing schedule or doctor, check for conflicts
    if any(k in update_data for k in ("doctor_id", "appointment_date", "appointment_time")):
        doctor_id = update_data.get("doctor_id", db_appointment.doctor_id)
        appointment_date = update_data.get("appointment_date", db_appointment.appointment_date)
        appointment_time = update_data.get("appointment_time", db_appointment.appointment_time)

        if _doctor_conflict_exists(db, doctor_id, appointment_date, appointment_time, exclude_appointment_id=appointment_id):
            raise ValueError("Doctor is not available at this time")

    for field, value in update_data.items():
        setattr(db_appointment, field, value)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment


def delete_appointment(db: Session, appointment_id: int) -> Optional[models.Appointment]:
    db_appointment = get_appointment(db, appointment_id)
    if db_appointment:
        db.delete(db_appointment)
        db.commit()
        return db_appointment
    return None


def get_appointments_by_date_range(db: Session, start_date: date, end_date: date, doctor_id: Optional[int] = None) -> List[models.Appointment]:
    query = (
        db.query(models.Appointment)
        .options(joinedload(models.Appointment.patient), joinedload(models.Appointment.doctor))
        .filter(models.Appointment.appointment_date >= start_date, models.Appointment.appointment_date <= end_date)
    )
    if doctor_id:
        query = query.filter(models.Appointment.doctor_id == doctor_id)
    return query.all()
