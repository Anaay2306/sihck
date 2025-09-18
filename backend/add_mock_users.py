import asyncio
from sqlalchemy.orm import Session
from database import SessionLocal
from models import User, Doctor, Patient, UserRole
from utils import get_password_hash
from datetime import datetime

def add_mock_users():
    """Add specific mock users as requested"""
    
    db = SessionLocal()
    
    try:
        print("Adding mock login credentials...")
        
        # Mock Patients (Password: patient123)
        patients_data = [
            {"name": "Priya Sharma", "email": "priya.sharma@example.com", "age": 28, "village": "Rajpur Village", "gender": "female"},
            {"name": "Rajesh Kumar", "email": "rajesh.kumar@example.com", "age": 45, "village": "Sundarpur Village", "gender": "male"},
            {"name": "Meera Devi", "email": "meera.devi@example.com", "age": 35, "village": "Greenfield Village", "gender": "female"},
            {"name": "Suresh Patel", "email": "suresh.patel@example.com", "age": 52, "village": "Riverside Village", "gender": "male"},
            {"name": "Anita Singh", "email": "anita.singh@example.com", "age": 31, "village": "Hillside Village", "gender": "female"}
        ]
        
        # Mock Doctors (Password: doctor123)
        doctors_data = [
            {"name": "Dr. Amit Verma", "email": "dr.amit.verma@example.com", "specialization": "General Medicine", "license_number": "MED001"},
            {"name": "Dr. Sunita Gupta", "email": "dr.sunita.gupta@example.com", "specialization": "Pediatrics", "license_number": "PED001"},
            {"name": "Dr. Ravi Sharma", "email": "dr.ravi.sharma@example.com", "specialization": "Cardiology", "license_number": "CAR001"}
        ]
        
        # Add Patients
        print("Creating patient accounts...")
        for patient_data in patients_data:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == patient_data["email"]).first()
            if existing_user:
                print(f"Patient {patient_data['email']} already exists, skipping...")
                continue
                
            # Create User
            user = User(
                name=patient_data["name"],
                email=patient_data["email"],
                password=get_password_hash("patient123"),
                role=UserRole.patient,
                phone=f"+91-98765{patient_data['age']:05d}"  # Generate phone number
            )
            db.add(user)
            db.flush()  # Get the user ID
            
            # Create Patient
            patient = Patient(
                user_id=user.id,
                age=patient_data["age"],
                gender=patient_data["gender"],
                village=patient_data["village"],
                medical_history="No significant medical history"
            )
            db.add(patient)
            print(f"Created patient: {patient_data['name']} ({patient_data['email']})")
        
        # Add Doctors
        print("Creating doctor accounts...")
        for doctor_data in doctors_data:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == doctor_data["email"]).first()
            if existing_user:
                print(f"Doctor {doctor_data['email']} already exists, skipping...")
                continue
                
            # Create User
            user = User(
                name=doctor_data["name"],
                email=doctor_data["email"],
                password=get_password_hash("doctor123"),
                role=UserRole.doctor,
                phone=f"+91-98765{len(doctor_data['name']):05d}"  # Generate phone number
            )
            db.add(user)
            db.flush()  # Get the user ID
            
            # Create Doctor
            doctor = Doctor(
                user_id=user.id,
                specialization=doctor_data["specialization"],
                license_number=doctor_data["license_number"],
                is_available=True,
                experience_years=10
            )
            db.add(doctor)
            print(f"Created doctor: {doctor_data['name']} ({doctor_data['email']})")
        
        db.commit()
        
        print("\n" + "="*50)
        print("MOCK USERS ADDED SUCCESSFULLY!")
        print("="*50)
        print("\nPatients (Password: patient123)")
        print("-" * 30)
        for patient_data in patients_data:
            print(f"{patient_data['email']} - {patient_data['age']}y, {patient_data['village']}")
        
        print("\nDoctors (Password: doctor123)")
        print("-" * 30)
        for doctor_data in doctors_data:
            print(f"{doctor_data['email']} - {doctor_data['specialization']}")
        
        print("\n" + "="*50)
        
    except Exception as e:
        print(f"Error adding mock users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_mock_users()
