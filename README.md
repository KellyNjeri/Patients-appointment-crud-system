# Patient Appointment API

A comprehensive CRUD (Create, Read, Update, Delete) REST API built with FastAPI for managing patients, doctors, and appointments in a healthcare system.

## Features

- **Patient Management**: Create, read, update, and delete patient records
- **Doctor Management**: Manage doctor profiles with specializations
- **Appointment Scheduling**: Schedule, update, and manage appointments with conflict detection
- **Relationship Management**: Handle patient-doctor-appointment relationships
- **Data Validation**: Comprehensive input validation using Pydantic
- **Database Support**: SQLite (default) or PostgreSQL
- **Auto-generated Documentation**: Interactive API docs with Swagger UI
- **Error Handling**: Proper HTTP status codes and error messages

## Project Structure

```
patient-appointment-api/
├── app/
│   ├── __init__.py          # Package initializer
│   ├── main.py              # FastAPI application and route definitions
│   ├── database.py          # Database configuration and connection
│   ├── models.py            # SQLAlchemy ORM models
│   ├── schemas.py           # Pydantic schemas for request/response validation
│   └── crud.py              # Database CRUD operations
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Installation and Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd patient-appointment-api
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Environment Configuration (Optional)

Create a `.env` file in the root directory for custom database configuration:

```env
# For PostgreSQL
DATABASE_URL=postgresql://username:password@localhost/dbname

# For SQLite (default)
# DATABASE_URL=sqlite:///./patient_appointment.db
```

### Step 5: Run the Application

```bash
# Run with uvicorn
uvicorn app.main:app --reload

# Or run the main.py file directly
python -m app.main
```

The API will be available at:
- **Application**: http://localhost:8000
- **Interactive API Documentation**: http://localhost:8000/docs
- **Alternative Documentation**: http://localhost:8000/redoc

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Patient Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/patients/` | Create a new patient |
| GET | `/patients/` | Get all patients (with pagination) |
| GET | `/patients/{patient_id}` | Get a specific patient |
| GET | `/patients/{patient_id}/appointments` | Get patient with their appointments |
| PUT | `/patients/{patient_id}` | Update a patient |
| DELETE | `/patients/{patient_id}` | Delete a patient |

### Doctor Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/doctors/` | Create a new doctor |
| GET | `/doctors/` | Get all doctors (with optional specialization filter) |
| GET | `/doctors/{doctor_id}` | Get a specific doctor |
| GET | `/doctors/{doctor_id}/appointments` | Get doctor with their appointments |
| PUT | `/doctors/{doctor_id}` | Update a doctor |
| DELETE | `/doctors/{doctor_id}` | Delete a doctor |

### Appointment Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/appointments/` | Create a new appointment |
| GET | `/appointments/` | Get all appointments (with optional filters) |
| GET | `/appointments/{appointment_id}` | Get a specific appointment |
| GET | `/appointments/date-range/` | Get appointments within a date range |
| PUT | `/appointments/{appointment_id}` | Update an appointment |
| DELETE | `/appointments/{appointment_id}` | Delete an appointment |

### Utility Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API welcome message |
| GET | `/health` | Health check endpoint |

## Request/Response Examples

### Create a Patient

**Request:**
```bash
POST /patients/
Content-Type: application/json

{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@email.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "address": "123 Main St, City, State 12345",
    "emergency_contact": "Jane Doe - +1234567891"
}
```

**Response:**
```json
{
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@email.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15",
    "address": "123 Main St, City, State 12345",
    "emergency_contact": "Jane Doe - +1234567891",
    "created_at": "2024-01-01T10:00:00",
    "updated_at": "2024-01-01T10:00:00"
}
```

### Create a Doctor

**Request:**
```bash
POST /doctors/
Content-Type: application/json

{
    "first_name": "Dr. Sarah",
    "last_name": "Smith",
    "email": "sarah.smith@hospital.com",
    "phone": "+1987654321",
    "specialization": "Cardiology",
    "license_number": "MD123456"
}
```

### Create an Appointment

**Request:**
```bash
POST /appointments/
Content-Type: application/json

{
    "patient_id": 1,
    "doctor_id": 1,
    "appointment_date": "2024-01-15",
    "appointment_time": "10:30:00",
    "status": "scheduled",
    "reason": "Regular checkup",
    "notes": "Patient reports no symptoms"
}
```

### Get Appointments with Filters

**Request:**
```bash
GET /appointments/?patient_id=1&status=scheduled&limit=10
```

### Update Appointment Status

**Request:**
```bash
PUT /appointments/1
Content-Type: application/json

{
    "status": "completed",
    "notes": "Patient examined, prescribed medication"
}
```

## Query Parameters

### Pagination
- `skip`: Number of records to skip (default: 0)
- `limit`: Maximum number of records to return (default: 100)

### Filtering
- **Doctors**: `specialization` - Filter by specialization
- **Appointments**: `patient_id`, `doctor_id`, `status`, `appointment_date`
- **Date Range**: `start_date`, `end_date`, `doctor_id` (optional)

## Data Models

### Patient
```json
{
    "id": "integer",
    "first_name": "string (required)",
    "last_name": "string (required)",
    "email": "email (required, unique)",
    "phone": "string (required)",
    "date_of_birth": "date (required)",
    "address": "string (optional)",
    "emergency_contact": "string (optional)",
    "created_at": "datetime",
    "updated_at": "datetime"
}
```

### Doctor
```json
{
    "id": "integer",
    "first_name": "string (required)",
    "last_name": "string (required)",
    "email": "email (required, unique)",
    "phone": "string (required)",
    "specialization": "string (required)",
    "license_number": "string (required, unique)",
    "created_at": "datetime",
    "updated_at": "datetime"
}
```

### Appointment
```json
{
    "id": "integer",
    "patient_id": "integer (required)",
    "doctor_id": "integer (required)",
    "appointment_date": "date (required)",
    "appointment_time": "time (required)",
    "status": "string (scheduled/completed/cancelled/no_show)",
    "reason": "string (optional)",
    "notes": "string (optional)",
    "created_at": "datetime",
    "updated_at": "datetime"
}
```

## Business Rules

1. **Email Uniqueness**: Patient and doctor emails must be unique
2. **License Uniqueness**: Doctor license numbers must be unique
3. **Appointment Conflicts**: Cannot schedule two appointments for the same doctor at the same date and time
4. **Cascade Deletion**: Deleting a patient removes all their appointments
5. **Status Validation**: Appointment status must be one of: scheduled, completed, cancelled, no_show
6. **Foreign Key Validation**: Appointments must reference existing patients and doctors

## Error Handling

The API returns appropriate HTTP status codes:

- **200**: Successful GET, PUT requests
- **201**: Successful POST requests
- **400**: Bad request (validation errors, conflicts)
- **404**: Resource not found
- **422**: Unprocessable entity (invalid data format)

Error response format:
```json
{
    "detail": "Error description"
}
```

## Database

### Default Configuration
The application uses SQLite by default with the database file `patient_appointment.db` created in the project root.

### PostgreSQL Configuration
To use PostgreSQL, set the `DATABASE_URL` environment variable:
```bash
DATABASE_URL=postgresql://username:password@localhost/dbname
```

### Database Schema
The application automatically creates the following tables:
- `patients` - Patient information
- `doctors` - Doctor profiles
- `appointments` - Appointment records with foreign keys to patients and doctors

## Testing the API

### Using curl

```bash
# Create a patient
curl -X POST "http://localhost:8000/patients/" \
     -H "Content-Type: application/json" \
     -d '{"first_name":"John","last_name":"Doe","email":"john@example.com","phone":"+1234567890","date_of_birth":"1990-01-15"}'

# Get all patients
curl -X GET "http://localhost:8000/patients/"

# Get patient by ID
curl -X GET "http://localhost:8000/patients/1"
```

### Using Python requests

```python
import requests

# Create a patient
patient_data = {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "date_of_birth": "1990-01-15"
}

response = requests.post("http://localhost:8000/patients/", json=patient_data)
print(response.json())
```

## Development

### Adding New Features

1. **Models**: Add new SQLAlchemy models in `app/models.py`
2. **Schemas**: Define Pydantic schemas in `app/schemas.py`
3. **CRUD Operations**: Implement database operations in `app/crud.py`
4. **API Endpoints**: Add FastAPI routes in `app/main.py`

### Database Migrations

For production environments, consider using Alembic for database migrations:

```bash
# Install Alembic
pip install alembic

# Initialize Alembic
alembic init alembic

# Generate migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head
```

## Production Deployment

### Environment Variables
Set these environment variables in production:
- `DATABASE_URL`: Production database connection string
- `SECRET_KEY`: For any security features you might add

### Running in Production
```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support  

If you encounter any issues or have feature requests, please open an issue in this repository.  
Contributions are welcome—feel free to fork the repo and submit a pull request!  

📩 For direct support or collaboration, you can reach me via GitHub https://github.com/KellyNjeri
