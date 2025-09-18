from sqlalchemy.orm import Session
from database import SessionLocal
from models import User, Doctor, Patient, Queue, EmergencyAlert, QueueStatus
from datetime import datetime, timedelta
import random

def populate_dashboard_data():
    """Populate database with realistic data for dashboard testing"""
    
    db = SessionLocal()
    
    try:
        print("Populating dashboard data...")
        
        # Get existing users
        patients = db.query(Patient).all()
        doctors = db.query(Doctor).all()
        
        if not patients or not doctors:
            print("No patients or doctors found. Please run seed_data.py first.")
            return
        
        print(f"Found {len(patients)} patients and {len(doctors)} doctors")
        
        # Clear existing queue and emergency data
        db.query(Queue).delete()
        db.query(EmergencyAlert).delete()
        db.commit()
        
        # Create queue entries with various statuses
        queue_entries = []
        
        # Active consultations (in progress)
        for i in range(15):  # 15 active consultations
            patient = random.choice(patients)
            doctor = random.choice(doctors)
            
            queue_entry = Queue(
                patient_id=patient.id,
                doctor_id=doctor.id,
                status=QueueStatus.IN_PROGRESS,
                priority=random.randint(1, 3),  # 1=low, 2=medium, 3=high
                symptoms_brief=f"Patient consultation #{i+1}",
                created_at=datetime.now() - timedelta(minutes=random.randint(5, 120)),
                started_at=datetime.now() - timedelta(minutes=random.randint(1, 60))
            )
            queue_entries.append(queue_entry)
        
        # Waiting queue (8 patients waiting)
        for i in range(8):
            patient = random.choice(patients)
            
            queue_entry = Queue(
                patient_id=patient.id,
                doctor_id=None,  # Not assigned yet
                status=QueueStatus.WAITING,
                priority=random.randint(1, 4),  # Including emergency priority
                symptoms_brief=f"Waiting patient #{i+1}",
                created_at=datetime.now() - timedelta(minutes=random.randint(1, 30))
            )
            queue_entries.append(queue_entry)
        
        # Some completed consultations from today
        for i in range(25):
            patient = random.choice(patients)
            doctor = random.choice(doctors)
            
            completed_time = datetime.now() - timedelta(hours=random.randint(1, 8))
            
            queue_entry = Queue(
                patient_id=patient.id,
                doctor_id=doctor.id,
                status=QueueStatus.COMPLETED,
                priority=random.randint(1, 3),
                symptoms_brief=f"Completed consultation #{i+1}",
                created_at=completed_time - timedelta(minutes=random.randint(15, 60)),
                started_at=completed_time - timedelta(minutes=random.randint(5, 45)),
                completed_at=completed_time
            )
            queue_entries.append(queue_entry)
        
        # Add all queue entries
        for entry in queue_entries:
            db.add(entry)
        
        # Create emergency alerts (3 active)
        emergency_types = ["Cardiac Emergency", "Respiratory Distress", "Severe Trauma", "Stroke", "Allergic Reaction"]
        locations = ["Village Center", "Rural Clinic", "Home Visit", "Community Health Center", "Mobile Unit"]
        
        for i in range(3):  # 3 active emergency cases
            patient = random.choice(patients)
            
            emergency = EmergencyAlert(
                patient_id=patient.id,
                doctor_id=random.choice(doctors).id if random.random() > 0.3 else None,  # 70% assigned
                alert_type=random.choice(emergency_types),
                location=random.choice(locations),
                description=f"Emergency case #{i+1} - requires immediate attention",
                status="active",
                created_at=datetime.now() - timedelta(minutes=random.randint(5, 120))
            )
            db.add(emergency)
        
        # Create some resolved emergency alerts for recent activity
        for i in range(2):
            patient = random.choice(patients)
            doctor = random.choice(doctors)
            
            resolved_time = datetime.now() - timedelta(hours=random.randint(1, 6))
            
            emergency = EmergencyAlert(
                patient_id=patient.id,
                doctor_id=doctor.id,
                alert_type=random.choice(emergency_types),
                location=random.choice(locations),
                description=f"Resolved emergency case #{i+1}",
                status="resolved",
                created_at=resolved_time - timedelta(minutes=random.randint(30, 120)),
                resolved_at=resolved_time
            )
            db.add(emergency)
        
        db.commit()
        
        print("\n" + "="*60)
        print("DASHBOARD DATA POPULATED SUCCESSFULLY!")
        print("="*60)
        print("\nCreated:")
        print(f"• 15 Active Consultations (in progress)")
        print(f"• 8 Patients in Waiting Queue")
        print(f"• 25 Completed Consultations (today)")
        print(f"• 3 Active Emergency Cases")
        print(f"• 2 Resolved Emergency Cases")
        print("\nExpected Dashboard Stats:")
        print(f"• Total Patients: {len(patients)}")
        print(f"• Active Doctors: {len(doctors)}")
        print(f"• Active Consultations: 15")
        print(f"• Emergency Cases: 3")
        print(f"• Waiting Queue: 8")
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"Error populating dashboard data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_dashboard_data()
