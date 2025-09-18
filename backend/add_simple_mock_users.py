from sqlalchemy.orm import Session
from database import SessionLocal
from models import User, Doctor, Patient, UserRole
from utils import get_password_hash

def add_simple_mock_users():
    """Add specific mock users with error handling"""
    
    db = SessionLocal()
    
    try:
        print("Adding mock login credentials...")
        
        # Mock Patients (Password: patient123)
        patients_data = [
            {"name": "Priya Sharma", "email": "priya.sharma@example.com", "age": 28, "village": "Rajpur Village"},
            {"name": "Rajesh Kumar", "email": "rajesh.kumar@example.com", "age": 45, "village": "Sundarpur Village"},
            {"name": "Meera Devi", "email": "meera.devi@example.com", "age": 35, "village": "Greenfield Village"},
            {"name": "Suresh Patel", "email": "suresh.patel@example.com", "age": 52, "village": "Riverside Village"},
            {"name": "Anita Singh", "email": "anita.singh@example.com", "age": 31, "village": "Hillside Village"}
        ]
        
        # Mock Doctors (Password: doctor123)
        doctors_data = [
            {"name": "Dr. Amit Verma", "email": "dr.amit.verma@example.com", "specialization": "General Medicine"},
            {"name": "Dr. Sunita Gupta", "email": "dr.sunita.gupta@example.com", "specialization": "Pediatrics"},
            {"name": "Dr. Ravi Sharma", "email": "dr.ravi.sharma@example.com", "specialization": "Cardiology"}
        ]
        
        # Add Patients
        print("Creating patient accounts...")
        for i, patient_data in enumerate(patients_data):
            try:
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
                    phone=f"+91-987654{i+10:04d}"
                )
                db.add(user)
                db.flush()  # Get the user ID
                
                # Create Patient
                patient = Patient(
                    user_id=user.id,
                    age=patient_data["age"],
                    gender="female" if "Priya" in patient_data["name"] or "Meera" in patient_data["name"] or "Anita" in patient_data["name"] else "male",
                    village=patient_data["village"]
                )
                db.add(patient)
                db.commit()
                print(f"✓ Created patient: {patient_data['name']} ({patient_data['email']})")
                
            except Exception as e:
                print(f"✗ Error creating patient {patient_data['email']}: {e}")
                db.rollback()
        
        # Add Doctors
        print("Creating doctor accounts...")
        for i, doctor_data in enumerate(doctors_data):
            try:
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
                    phone=f"+91-987655{i+10:04d}"
                )
                db.add(user)
                db.flush()  # Get the user ID
                
                # Create Doctor
                doctor = Doctor(
                    user_id=user.id,
                    specialization=doctor_data["specialization"],
                    license_number=f"LIC{i+100:03d}",
                    is_available=True
                )
                db.add(doctor)
                db.commit()
                print(f"✓ Created doctor: {doctor_data['name']} ({doctor_data['email']})")
                
            except Exception as e:
                print(f"✗ Error creating doctor {doctor_data['email']}: {e}")
                db.rollback()
        
        print("\n" + "="*60)
        print("MOCK USERS CREATION COMPLETED!")
        print("="*60)
        print("\nPatients (Password: patient123)")
        print("-" * 40)
        for patient_data in patients_data:
            print(f"• {patient_data['email']} - {patient_data['age']}y, {patient_data['village']}")
        
        print("\nDoctors (Password: doctor123)")
        print("-" * 40)
        for doctor_data in doctors_data:
            print(f"• {doctor_data['email']} - {doctor_data['specialization']}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"General error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_simple_mock_users()
