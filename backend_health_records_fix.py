#!/usr/bin/env python3
"""
Backend Health Records Fix - Ensure API returns proper data
This script provides fixes and enhancements for the health records backend API.
"""

# Enhanced backend route with better error handling and debugging
ENHANCED_RECORDS_ROUTE = '''
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_, func, desc, asc
from typing import List, Optional
from datetime import datetime, timedelta
from database import get_db
from models import Record, User, Patient, Doctor, EmergencyAlert, Queue
from schemas import RecordResponse, RecordCreate
from .auth import get_current_user, get_user_role_string
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/records", tags=["records"])

@router.get("/my-records")
def get_my_records(
    record_type: Optional[str] = Query(None, description="Filter by record type: consultation, emergency, all"),
    search: Optional[str] = Query(None, description="Search in symptoms, diagnosis, or notes"),
    doctor_name: Optional[str] = Query(None, description="Filter by doctor name"),
    start_date: Optional[datetime] = Query(None, description="Filter records from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter records until this date"),
    limit: Optional[int] = Query(50, description="Maximum number of records to return"),
    offset: Optional[int] = Query(0, description="Number of records to skip"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive health records for the current user with advanced filtering"""
    
    logger.info(f"Health records request from user: {current_user.name} ({current_user.id})")
    logger.info(f"Filters: type={record_type}, search={search}, doctor={doctor_name}")
    
    try:
        user_role = get_user_role_string(current_user)
        logger.info(f"User role: {user_role}")
        
        if user_role == "patient":
            return get_patient_records(
                db, current_user, record_type, search, doctor_name, 
                start_date, end_date, limit, offset
            )
        elif user_role == "doctor":
            return get_doctor_records(
                db, current_user, record_type, search, 
                start_date, end_date, limit, offset
            )
        else:
            raise HTTPException(
                status_code=403, 
                detail=f"Role '{user_role}' not authorized to access health records"
            )
            
    except Exception as e:
        logger.error(f"Error in get_my_records: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

def get_patient_records(db, current_user, record_type, search, doctor_name, start_date, end_date, limit, offset):
    """Get records for a patient"""
    
    # Find patient profile
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        logger.error(f"Patient profile not found for user {current_user.id}")
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    logger.info(f"Found patient: {patient.id}")
    
    # Get consultation records
    consultation_query = db.query(Record).options(
        joinedload(Record.doctor).joinedload(Doctor.user)
    ).filter(Record.patient_id == patient.id)
    
    # Get emergency records
    emergency_query = db.query(EmergencyAlert).options(
        joinedload(EmergencyAlert.doctor).joinedload(Doctor.user)
    ).filter(EmergencyAlert.patient_id == patient.id)
    
    # Apply filters
    if search:
        consultation_query = consultation_query.filter(
            or_(
                Record.symptoms.ilike(f"%{search}%"),
                Record.diagnosis.ilike(f"%{search}%"),
                Record.notes.ilike(f"%{search}%"),
                Record.prescriptions.ilike(f"%{search}%")
            )
        )
        emergency_query = emergency_query.filter(
            EmergencyAlert.description.ilike(f"%{search}%")
        )
    
    if doctor_name:
        consultation_query = consultation_query.join(Doctor).join(User).filter(
            User.name.ilike(f"%{doctor_name}%")
        )
    
    if start_date:
        consultation_query = consultation_query.filter(Record.created_at >= start_date)
        emergency_query = emergency_query.filter(EmergencyAlert.created_at >= start_date)
    
    if end_date:
        consultation_query = consultation_query.filter(Record.created_at <= end_date)
        emergency_query = emergency_query.filter(EmergencyAlert.created_at <= end_date)
    
    # Combine records based on type filter
    all_records = []
    
    if record_type in [None, "all", "consultation"]:
        consultations = consultation_query.order_by(Record.created_at.desc()).all()
        logger.info(f"Found {len(consultations)} consultation records")
        
        for record in consultations:
            doctor_name_str = "Unknown"
            doctor_specialization = "General"
            
            if record.doctor and record.doctor.user:
                doctor_name_str = record.doctor.user.name
                doctor_specialization = record.doctor.specialization or "General"
            
            all_records.append({
                "id": record.id,
                "type": "consultation",
                "date": record.created_at,
                "doctor_name": doctor_name_str,
                "doctor_specialization": doctor_specialization,
                "summary": record.diagnosis or (record.symptoms[:100] + "..." if len(record.symptoms or "") > 100 else record.symptoms),
                "symptoms": record.symptoms,
                "diagnosis": record.diagnosis,
                "prescriptions": record.prescriptions,
                "notes": record.notes,
                "follow_up_date": record.follow_up_date,
                "is_emergency": record.is_emergency,
                "created_at": record.created_at
            })
    
    if record_type in [None, "all", "emergency"]:
        emergencies = emergency_query.order_by(EmergencyAlert.created_at.desc()).all()
        logger.info(f"Found {len(emergencies)} emergency records")
        
        for alert in emergencies:
            assigned_doctor = "Unassigned"
            if alert.doctor_id:
                doctor = db.query(Doctor).options(joinedload(Doctor.user)).filter(Doctor.id == alert.doctor_id).first()
                assigned_doctor = doctor.user.name if doctor and doctor.user else "Unknown"
            
            all_records.append({
                "id": alert.id,
                "type": "emergency",
                "date": alert.created_at,
                "doctor_name": assigned_doctor,
                "doctor_specialization": "Emergency Medicine",
                "summary": f"{alert.alert_type.upper()} Emergency - {alert.description[:100]}{'...' if len(alert.description) > 100 else ''}",
                "symptoms": alert.description,
                "diagnosis": None,
                "prescriptions": None,
                "notes": f"Emergency Type: {alert.alert_type}, Location: {alert.location}, Status: {alert.status}",
                "follow_up_date": None,
                "is_emergency": True,
                "created_at": alert.created_at,
                "alert_type": alert.alert_type,
                "location": alert.location,
                "status": alert.status,
                "resolved_at": alert.resolved_at
            })
    
    # Sort all records by date (newest first)
    all_records.sort(key=lambda x: x["date"], reverse=True)
    
    # Apply pagination
    total_records = len(all_records)
    paginated_records = all_records[offset:offset + limit]
    
    logger.info(f"Returning {len(paginated_records)} records out of {total_records} total")
    
    return {
        "records": paginated_records,
        "total": total_records,
        "limit": limit,
        "offset": offset,
        "has_more": offset + limit < total_records,
        "debug_info": {
            "patient_id": patient.id,
            "user_id": current_user.id,
            "filters_applied": {
                "record_type": record_type,
                "search": search,
                "doctor_name": doctor_name,
                "date_range": f"{start_date} to {end_date}" if start_date or end_date else None
            }
        }
    }

def get_doctor_records(db, current_user, record_type, search, start_date, end_date, limit, offset):
    """Get records for a doctor"""
    
    doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    if not doctor:
        logger.error(f"Doctor profile not found for user {current_user.id}")
        raise HTTPException(status_code=404, detail="Doctor profile not found")
    
    logger.info(f"Found doctor: {doctor.id}")
    
    # For doctors, return records they've created
    query = db.query(Record).options(
        joinedload(Record.patient).joinedload(Patient.user)
    ).filter(Record.doctor_id == doctor.id)
    
    # Apply filters
    if search:
        query = query.filter(
            or_(
                Record.symptoms.ilike(f"%{search}%"),
                Record.diagnosis.ilike(f"%{search}%"),
                Record.notes.ilike(f"%{search}%")
            )
        )
    
    if start_date:
        query = query.filter(Record.created_at >= start_date)
    
    if end_date:
        query = query.filter(Record.created_at <= end_date)
    
    if record_type == "emergency":
        query = query.filter(Record.is_emergency == True)
    elif record_type == "consultation":
        query = query.filter(Record.is_emergency == False)
    
    total_query = query
    total_records = total_query.count()
    
    records = query.order_by(Record.created_at.desc()).offset(offset).limit(limit).all()
    
    logger.info(f"Found {len(records)} doctor records out of {total_records} total")
    
    formatted_records = []
    for record in records:
        patient_name = "Unknown"
        if record.patient and record.patient.user:
            patient_name = record.patient.user.name
        
        formatted_records.append({
            "id": record.id,
            "type": "consultation" if not record.is_emergency else "emergency",
            "date": record.created_at,
            "patient_name": patient_name,
            "summary": record.diagnosis or (record.symptoms[:100] + "..." if len(record.symptoms or "") > 100 else record.symptoms),
            "symptoms": record.symptoms,
            "diagnosis": record.diagnosis,
            "prescriptions": record.prescriptions,
            "notes": record.notes,
            "follow_up_date": record.follow_up_date,
            "is_emergency": record.is_emergency,
            "created_at": record.created_at
        })
    
    return {
        "records": formatted_records,
        "total": total_records,
        "limit": limit,
        "offset": offset,
        "has_more": offset + limit < total_records,
        "debug_info": {
            "doctor_id": doctor.id,
            "user_id": current_user.id,
            "filters_applied": {
                "record_type": record_type,
                "search": search,
                "date_range": f"{start_date} to {end_date}" if start_date or end_date else None
            }
        }
    }

# Add a debug endpoint for testing
@router.get("/debug/my-records")
def debug_my_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Debug endpoint to check user's record access"""
    
    user_role = get_user_role_string(current_user)
    
    debug_info = {
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": user_role
        },
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if user_role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient:
            debug_info["patient"] = {
                "id": patient.id,
                "age": patient.age,
                "village": patient.village
            }
            
            # Count records
            consultation_count = db.query(Record).filter(Record.patient_id == patient.id).count()
            emergency_count = db.query(EmergencyAlert).filter(EmergencyAlert.patient_id == patient.id).count()
            
            debug_info["record_counts"] = {
                "consultations": consultation_count,
                "emergencies": emergency_count,
                "total": consultation_count + emergency_count
            }
        else:
            debug_info["error"] = "Patient profile not found"
    
    elif user_role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if doctor:
            debug_info["doctor"] = {
                "id": doctor.id,
                "specialization": doctor.specialization,
                "location": doctor.location
            }
            
            # Count records
            record_count = db.query(Record).filter(Record.doctor_id == doctor.id).count()
            
            debug_info["record_counts"] = {
                "created_records": record_count
            }
        else:
            debug_info["error"] = "Doctor profile not found"
    
    return debug_info
'''

# Sample data creation script
SAMPLE_DATA_SCRIPT = '''
# Sample data creation for testing
def create_sample_health_records(db: Session, patient_id: int, doctor_id: int):
    """Create sample health records for testing"""
    
    sample_records = [
        {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "symptoms": "High fever (102°F), severe headache, body aches, and fatigue for 3 days",
            "diagnosis": "Viral fever with dehydration",
            "prescriptions": "Paracetamol 500mg TID, ORS solution, complete bed rest for 5 days",
            "notes": "Patient advised to increase fluid intake. Follow-up if fever persists beyond 5 days.",
            "is_emergency": False
        },
        {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "symptoms": "Persistent dry cough for 2 weeks, mild fever, throat irritation",
            "diagnosis": "Upper respiratory tract infection",
            "prescriptions": "Azithromycin 500mg OD x 3 days, Dextromethorphan cough syrup",
            "notes": "Chest X-ray normal. Advised to avoid cold foods and drinks.",
            "is_emergency": False
        },
        {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "symptoms": "Sudden onset severe chest pain, shortness of breath, sweating",
            "diagnosis": "Acute chest pain - cardiac evaluation required",
            "prescriptions": "Aspirin 75mg, Atorvastatin 20mg, referred to cardiology",
            "notes": "ECG shows minor abnormalities. Patient stable now. Urgent cardiology consultation arranged.",
            "is_emergency": True
        }
    ]
    
    created_records = []
    for record_data in sample_records:
        record = Record(**record_data)
        db.add(record)
        created_records.append(record)
    
    db.commit()
    return created_records
'''

if __name__ == "__main__":
    print("Backend Health Records Fix")
    print("=" * 50)
    print("This file contains enhanced backend code for health records.")
    print("Key improvements:")
    print("• Better error handling and logging")
    print("• Comprehensive data validation")
    print("• Debug endpoints for testing")
    print("• Sample data creation functions")
    print("• Proper null handling for missing data")
    print()
    print("To apply these fixes:")
    print("1. Replace the content in backend/routes/records.py")
    print("2. Add the debug endpoint for testing")
    print("3. Use the sample data script to create test records")
    print("4. Test with the debug_health_records.py script")
