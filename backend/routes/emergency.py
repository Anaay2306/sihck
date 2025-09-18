from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from database import get_db
from models import EmergencyAlert, User, Patient, Doctor, UserRole
from schemas import EmergencyAlertResponse, EmergencyAlertCreate, EmergencyAlertCreateWithPatient, EmergencyAlertWithDetails
from .auth import get_current_user

router = APIRouter(prefix="/emergency", tags=["emergency"])

def get_user_role_string(user: User) -> str:
    """Helper function to get user role as string, handling both enum and string types"""
    if hasattr(user.role, 'value'):
        return user.role.value
    return str(user.role)

@router.get("/alerts", response_model=List[EmergencyAlertWithDetails])
def get_all_emergency_alerts(
    status: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if get_user_role_string(current_user) not in ["admin", "doctor", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized to view emergency alerts")
    
    query = db.query(EmergencyAlert).join(Patient).join(User, Patient.user_id == User.id)
    if status:
        query = query.filter(EmergencyAlert.status == status)
    
    alerts = query.order_by(EmergencyAlert.created_at.desc()).all()
    
    # Add patient and doctor names
    result = []
    for alert in alerts:
        alert_dict = {
            "id": alert.id,
            "patient_id": alert.patient_id,
            "doctor_id": alert.doctor_id,
            "alert_type": alert.alert_type,
            "location": alert.location,
            "description": alert.description,
            "status": alert.status,
            "created_at": alert.created_at,
            "resolved_at": alert.resolved_at,
            "patient_name": alert.patient.user.name if alert.patient else None,
            "doctor_name": alert.doctor.user.name if alert.doctor else None
        }
        result.append(alert_dict)
    
    return result

@router.get("/alerts/unassigned", response_model=List[EmergencyAlertResponse])
def get_unassigned_emergency_alerts(db: Session = Depends(get_db)):
    alerts = db.query(EmergencyAlert).filter(
        EmergencyAlert.status == "active",
        EmergencyAlert.doctor_id.is_(None)
    ).order_by(EmergencyAlert.created_at.asc()).all()
    return alerts

@router.get("/doctors/on-duty", response_model=List[dict])
def get_emergency_doctors_on_duty(db: Session = Depends(get_db)):
    """Get all doctors currently on emergency duty"""
    doctors = db.query(Doctor).join(User).filter(
        Doctor.emergency_status == True,
        Doctor.is_available == True
    ).all()
    
    # Include location and last seen information
    result = []
    for doctor in doctors:
        result.append({
            "id": doctor.id,
            "name": doctor.user.name,
            "specialization": doctor.specialization,
            "location": doctor.location,
            "last_seen": doctor.last_seen,
            "phone": doctor.user.phone
        })
    
    return result

@router.get("/doctors/nearest/{location}")
def find_nearest_emergency_doctors(
    location: str,
    db: Session = Depends(get_db)
):
    """Find nearest available emergency doctors to a location"""
    # This is a simplified version - in production, you'd use proper geolocation
    doctors = db.query(Doctor).join(User).filter(
        Doctor.emergency_status == True,
        Doctor.is_available == True
    ).all()
    
    # Simple location matching (in production, use proper distance calculation)
    nearest_doctors = []
    for doctor in doctors:
        if doctor.location and location.lower() in doctor.location.lower():
            nearest_doctors.append({
                "id": doctor.id,
                "name": doctor.user.name,
                "specialization": doctor.specialization,
                "location": doctor.location,
                "phone": doctor.user.phone,
                "distance": "nearby"  # Placeholder
            })
    
    # If no nearby doctors, return all emergency doctors
    if not nearest_doctors:
        for doctor in doctors:
            nearest_doctors.append({
                "id": doctor.id,
                "name": doctor.user.name,
                "specialization": doctor.specialization,
                "location": doctor.location,
                "phone": doctor.user.phone,
                "distance": "distant"
            })
    
    return nearest_doctors[:5]  # Return top 5

@router.post("/alert", response_model=EmergencyAlertResponse)
def create_emergency_alert(
    alert_data: EmergencyAlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Validate required fields
    if not alert_data.alert_type or not alert_data.alert_type.strip():
        raise HTTPException(status_code=400, detail="Emergency type is required")
    if not alert_data.location or not alert_data.location.strip():
        raise HTTPException(status_code=400, detail="Location is required")
    if not alert_data.description or not alert_data.description.strip():
        raise HTTPException(status_code=400, detail="Description is required")
    
    # Get patient from current user
    patient = None
    
    # Check if user is a patient
    user_role = get_user_role_string(current_user)
    if user_role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient profile not found. Please complete your profile first.")
    else:
        raise HTTPException(status_code=403, detail=f"Only patients can create emergency alerts. Current role: {user_role}")
    
    # Validate emergency type
    valid_types = ["cardiac", "respiratory", "trauma", "stroke", "poisoning", "allergic", "other"]
    if alert_data.alert_type.lower() not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid emergency type. Must be one of: {', '.join(valid_types)}")
    
    try:
        # Create emergency alert
        db_alert = EmergencyAlert(
            patient_id=patient.id,
            alert_type=alert_data.alert_type.lower(),
            location=alert_data.location.strip(),
            description=alert_data.description.strip(),
            status="active"
        )
        db.add(db_alert)
        db.commit()
        db.refresh(db_alert)
        
        # Auto-assign to nearest available emergency doctor
        nearest_doctors = db.query(Doctor).filter(
            Doctor.emergency_status == True,
            Doctor.is_available == True
        ).all()
        
        if nearest_doctors:
            # Simple assignment to first available doctor
            # In production, implement proper location-based assignment
            db_alert.doctor_id = nearest_doctors[0].id
            db_alert.status = "assigned"
            db.commit()
            db.refresh(db_alert)
        
        return db_alert
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create emergency alert: {str(e)}")

@router.post("/alert/admin", response_model=EmergencyAlertResponse)
def create_emergency_alert_admin(
    alert_data: EmergencyAlertCreateWithPatient,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Admin/Doctor endpoint to create emergency alerts for specific patients"""
    if get_user_role_string(current_user) not in ["admin", "doctor"]:
        raise HTTPException(status_code=403, detail="Only admins and doctors can use this endpoint")
    
    # Validate required fields
    if not alert_data.alert_type or not alert_data.alert_type.strip():
        raise HTTPException(status_code=400, detail="Emergency type is required")
    if not alert_data.location or not alert_data.location.strip():
        raise HTTPException(status_code=400, detail="Location is required")
    if not alert_data.description or not alert_data.description.strip():
        raise HTTPException(status_code=400, detail="Description is required")
    
    # Verify patient exists
    patient = db.query(Patient).filter(Patient.id == alert_data.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Validate emergency type
    valid_types = ["cardiac", "respiratory", "trauma", "stroke", "poisoning", "allergic", "other"]
    if alert_data.alert_type.lower() not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid emergency type. Must be one of: {', '.join(valid_types)}")
    
    try:
        # Create emergency alert
        db_alert = EmergencyAlert(
            patient_id=patient.id,
            alert_type=alert_data.alert_type.lower(),
            location=alert_data.location.strip(),
            description=alert_data.description.strip(),
            status="active"
        )
        db.add(db_alert)
        db.commit()
        db.refresh(db_alert)
        
        # Auto-assign to nearest available emergency doctor
        nearest_doctors = db.query(Doctor).filter(
            Doctor.emergency_status == True,
            Doctor.is_available == True
        ).all()
        
        if nearest_doctors:
            db_alert.doctor_id = nearest_doctors[0].id
            db_alert.status = "assigned"
            db.commit()
            db.refresh(db_alert)
        
        return db_alert
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create emergency alert: {str(e)}")

@router.put("/alert/{alert_id}/assign/{doctor_id}")
def assign_emergency_alert(
    alert_id: int,
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user_role = get_user_role_string(current_user)
    if user_role not in ["admin", "doctor"]:
        raise HTTPException(status_code=403, detail="Not authorized to assign emergency alerts")
    
    # Get the alert
    alert = db.query(EmergencyAlert).filter(EmergencyAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Emergency alert not found")
    
    # Check if alert is already assigned
    if alert.doctor_id and alert.status == "assigned":
        assigned_doctor = db.query(Doctor).filter(Doctor.id == alert.doctor_id).first()
        doctor_name = assigned_doctor.user.name if assigned_doctor else "Unknown"
        raise HTTPException(status_code=400, detail=f"Alert already assigned to Dr. {doctor_name}")
    
    # Get the doctor
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # For self-assignment, verify the doctor is assigning to themselves
    if user_role == "doctor":
        current_doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not current_doctor:
            raise HTTPException(status_code=404, detail="Doctor profile not found")
        if current_doctor.id != doctor_id:
            raise HTTPException(status_code=403, detail="Doctors can only assign alerts to themselves")
    
    # Check if doctor is available (relaxed emergency_status requirement)
    if not doctor.is_available:
        raise HTTPException(status_code=400, detail="Doctor is currently not available")
    
    try:
        # Assign the alert
        alert.doctor_id = doctor_id
        alert.status = "assigned"
        db.commit()
        db.refresh(alert)
        
        # Return detailed response with updated alert info
        return {
            "message": f"Emergency alert assigned to Dr. {doctor.user.name}",
            "alert_id": alert.id,
            "assigned_doctor_id": doctor.id,
            "assigned_doctor_name": doctor.user.name,
            "status": alert.status,
            "assigned_at": alert.created_at.isoformat() if alert.created_at else None
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to assign alert: {str(e)}")

@router.put("/alert/{alert_id}/assign-to-me")
def assign_emergency_alert_to_me(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Simplified endpoint for doctors to assign alerts to themselves"""
    user_role = get_user_role_string(current_user)
    if user_role != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can use this endpoint")
    
    # Get current doctor
    current_doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    if not current_doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")
    
    # Get the alert
    alert = db.query(EmergencyAlert).filter(EmergencyAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Emergency alert not found")
    
    # Check if alert is already assigned
    if alert.doctor_id and alert.status == "assigned":
        if alert.doctor_id == current_doctor.id:
            return {
                "message": "Alert already assigned to you",
                "alert_id": alert.id,
                "assigned_doctor_id": current_doctor.id,
                "assigned_doctor_name": current_doctor.user.name,
                "status": alert.status
            }
        else:
            assigned_doctor = db.query(Doctor).filter(Doctor.id == alert.doctor_id).first()
            doctor_name = assigned_doctor.user.name if assigned_doctor else "Unknown"
            raise HTTPException(status_code=400, detail=f"Alert already assigned to Dr. {doctor_name}")
    
    # Check if doctor is available
    if not current_doctor.is_available:
        raise HTTPException(status_code=400, detail="You are currently marked as unavailable. Please update your availability status first.")
    
    try:
        # Assign the alert
        alert.doctor_id = current_doctor.id
        alert.status = "assigned"
        db.commit()
        db.refresh(alert)
        
        # Return detailed response
        return {
            "message": f"Emergency alert assigned to you successfully",
            "alert_id": alert.id,
            "assigned_doctor_id": current_doctor.id,
            "assigned_doctor_name": current_doctor.user.name,
            "status": alert.status,
            "patient_name": alert.patient.user.name if alert.patient else None,
            "alert_type": alert.alert_type,
            "location": alert.location
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to assign alert: {str(e)}")

@router.put("/alert/{alert_id}/resolve")
def resolve_emergency_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(EmergencyAlert).filter(EmergencyAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Emergency alert not found")
    
    # Check authorization
    user_role = get_user_role_string(current_user)
    if user_role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor or alert.doctor_id != doctor.id:
            raise HTTPException(status_code=403, detail="Not authorized to resolve this alert")
    elif user_role not in ["admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    alert.status = "resolved"
    alert.resolved_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Emergency alert resolved successfully"}

@router.get("/analytics/response-times")
def get_emergency_response_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if get_user_role_string(current_user) not in ["admin", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized to view analytics")
    
    from sqlalchemy import func
    
    # Response time statistics (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    resolved_alerts = db.query(EmergencyAlert).filter(
        EmergencyAlert.status == "resolved",
        EmergencyAlert.created_at >= thirty_days_ago,
        EmergencyAlert.resolved_at.isnot(None)
    ).all()
    
    response_times = []
    for alert in resolved_alerts:
        response_time = (alert.resolved_at - alert.created_at).total_seconds() / 60  # in minutes
        response_times.append(response_time)
    
    avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    
    # Alert type distribution
    alert_types = db.query(
        EmergencyAlert.alert_type,
        func.count(EmergencyAlert.id).label("count")
    ).filter(EmergencyAlert.created_at >= thirty_days_ago).group_by(EmergencyAlert.alert_type).all()
    
    # Emergency doctor availability
    total_doctors = db.query(func.count(Doctor.id)).scalar()
    emergency_doctors = db.query(func.count(Doctor.id)).filter(Doctor.emergency_status == True).scalar()
    available_emergency_doctors = db.query(func.count(Doctor.id)).filter(
        Doctor.emergency_status == True,
        Doctor.is_available == True
    ).scalar()
    
    return {
        "response_times": {
            "average_minutes": round(avg_response_time, 2),
            "total_resolved": len(response_times)
        },
        "alert_types": [{"type": alert[0], "count": alert[1]} for alert in alert_types],
        "doctor_availability": {
            "total_doctors": total_doctors,
            "emergency_doctors": emergency_doctors,
            "available_emergency_doctors": available_emergency_doctors
        }
    }

@router.get("/alerts/patient/{patient_id}", response_model=List[EmergencyAlertResponse])
def get_patient_emergency_alerts(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all emergency alerts for a specific patient"""
    # Check authorization
    user_role = get_user_role_string(current_user)
    if user_role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient or patient.id != patient_id:
            raise HTTPException(status_code=403, detail="Patients can only view their own emergency alerts")
    elif user_role not in ["admin", "doctor"]:
        raise HTTPException(status_code=403, detail="Not authorized to view patient emergency alerts")
    
    alerts = db.query(EmergencyAlert).filter(
        EmergencyAlert.patient_id == patient_id
    ).order_by(EmergencyAlert.created_at.desc()).all()
    
    return alerts

@router.get("/alerts/my-reports", response_model=List[EmergencyAlertResponse])
def get_my_emergency_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all emergency reports for the current patient"""
    if get_user_role_string(current_user) != "patient":
        raise HTTPException(status_code=403, detail="Only patients can access this endpoint")
    
    # Get patient record
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    alerts = db.query(EmergencyAlert).filter(
        EmergencyAlert.patient_id == patient.id
    ).order_by(EmergencyAlert.created_at.desc()).all()
    
    return alerts

@router.get("/alerts/doctor-assigned", response_model=List[EmergencyAlertResponse])
def get_doctor_assigned_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all emergency alerts assigned to the current doctor"""
    if get_user_role_string(current_user) != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can access this endpoint")
    
    # Get doctor record
    doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")
    
    alerts = db.query(EmergencyAlert).filter(
        EmergencyAlert.doctor_id == doctor.id
    ).order_by(EmergencyAlert.created_at.desc()).all()
    
    return alerts

@router.post("/test-alert")
def create_test_emergency_alert(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a test emergency alert for system testing"""
    if get_user_role_string(current_user) not in ["admin"]:
        raise HTTPException(status_code=403, detail="Only admins can create test alerts")
    
    # Find a test patient or create one
    test_patient = db.query(Patient).first()
    if not test_patient:
        raise HTTPException(status_code=404, detail="No patients found for test alert")
    
    test_alert = EmergencyAlert(
        patient_id=test_patient.id,
        alert_type="test",
        location="Test Location",
        description="This is a test emergency alert for system verification",
        status="active"
    )
    
    db.add(test_alert)
    db.commit()
    db.refresh(test_alert)
    
    return {"message": "Test emergency alert created", "alert_id": test_alert.id}
