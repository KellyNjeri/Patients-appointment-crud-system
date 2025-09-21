from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import date, time, datetime
from enum import Enum as PyEnum


class AppointmentStatus(str, PyEnum):
    scheduled = "scheduled"
    completed = "completed"
    cancelled = "cancelled"
    no_show = "no_show"


# --- Patient Schemas ---
class PatientBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    date_of_birth: date
    address: Optional[str] = None
    emergency_contact: Optional[str] = None

    @validator("phone")
    def phone_must_be_valid(cls, v: str) -> str:
        # Simple international phone check (starts with optional +, 7-15 digits)
        import re

        pattern = r"^\+?\d{7,15}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid phone number format. Use + and digits only (7-15 digits).")
        return v

    model_config = {"from_attributes": True}


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None

    model_config = {"from_attributes": True}


class Patient(PatientBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Doctor Schemas ---
class DoctorBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    specialization: str
    license_number: str

    @validator("phone")
    def phone_must_be_valid(cls, v: str) -> str:
        import re

        pattern = r"^\+?\d{7,15}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid phone number format. Use + and digits only (7-15 digits).")
        return v

    model_config = {"from_attributes": True}


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    specialization: Optional[str] = None
    license_number: Optional[str] = None

    model_config = {"from_attributes": True}


class Doctor(DoctorBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Appointment Schemas ---
class AppointmentBase(BaseModel):
    patient_id: int
    doctor_id: int
    appointment_date: date
    appointment_time: time
    status: AppointmentStatus = AppointmentStatus.scheduled
    reason: Optional[str] = None
    notes: Optional[str] = None

    @validator("appointment_date")
    def date_not_in_past(cls, v: date) -> date:
        if v < date.today():
            raise ValueError("Appointment date cannot be in the past.")
        return v

    model_config = {"from_attributes": True}


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(BaseModel):
    patient_id: Optional[int] = None
    doctor_id: Optional[int] = None
    appointment_date: Optional[date] = None
    appointment_time: Optional[time] = None
    status: Optional[AppointmentStatus] = None
    reason: Optional[str] = None
    notes: Optional[str] = None

    model_config = {"from_attributes": True}


class Appointment(AppointmentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    patient: Optional[Patient] = None
    doctor: Optional[Doctor] = None

    model_config = {"from_attributes": True}


# Response schemas with relationships
class PatientWithAppointments(Patient):
    appointments: List[Appointment] = Field(default_factory=list)


class DoctorWithAppointments(Doctor):
    appointments: List[Appointment] = Field(default_factory=list)
