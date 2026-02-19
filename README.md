# VAPI Voice Agent Demo - Appointment Booking System

This repository contains a FastAPI-based backend designed to handle voice-driven appointment bookings. It is specifically built to integrate with the **VAPI** (Voice AI) platform, allowing for seamless voice interactions for scheduling, cancelling, and rescheduling appointments.

## 🚀 Features

- **Create Appointment**: Automatically schedule appointments with user details and purpose.
- **Cancel Appointment**: Cancel existing scheduled appointments via phone number.
- **Reschedule Appointment**: Change the time of an existing appointment.
- **List Appointments**: Retrieve a list of all upcoming scheduled appointments for a specific user.
- **Slot Conflict Resolution**: Automatically checks for booking conflicts to prevent double-booking.

## 🛠️ Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: [PostgreSQL](https://www.postgresql.org/)
- **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
- **Validation**: [Pydantic](https://docs.pydantic.dev/)
- **Voice Platform**: [VAPI](https://vapi.ai/)

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL database
- VAPI Account (for voice integration)

## 🔧 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/rahulsingh-steves/R_vapi_call.git
   cd R_vapi_call
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Environment Variables**:
   Create a `.env` file in the root directory and add your database configuration:
   ```env
   DATABASE_URL=postgresql://user:password@localhost:5432/dbname
   ```

5. **Run the Application**:
   ```bash
   uvicorn main:app --reload
   ```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/create` | Create a new appointment |
| POST | `/cancel` | Cancel an active appointment |
| POST | `/reschedule` | Reschedule an existing appointment |
| GET | `/list` | List all upcoming meetings for a user |

## 🏗️ Project Structure

- `main.py`: Main FastAPI entry point with endpoint logic.
- `app.py`: Alternative implementation of the booking logic.
- `validator.py`: Pydantic models for request validation.
- `db_config/`: Database connection and model definitions.
- `requirements.txt`: Python package dependencies.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.
