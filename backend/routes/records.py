from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_, func, desc, asc
from typing import List, Optional
from datetime import datetime, timedelta
from database import get_db
from models import Record, User, Patient, Doctor, EmergencyAlert, Queue
from schemas import RecordResponse, RecordCreate
from .auth import get_current_user, get_user_role_string

router = APIRouter(prefix="/records", tags=["records"])

@router.get("/", response_model=List[RecordResponse])
def get_all_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized to view all records")
    
    records = db.query(Record).all()
    return records

@router.get("/patient/{patient_id}", response_model=List[RecordResponse])
def get_patient_records(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if current user can access this patient's records
    if current_user.role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient or patient.id != patient_id:
            raise HTTPException(status_code=403, detail="Not authorized to view these records")
    elif current_user.role not in ["admin", "doctor", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    records = db.query(Record).filter(Record.patient_id == patient_id).order_by(Record.created_at.desc()).all()
    return records

@router.get("/doctor/{doctor_id}", response_model=List[RecordResponse])
def get_doctor_records(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if current user can access this doctor's records
    if current_user.role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor or doctor.id != doctor_id:
            raise HTTPException(status_code=403, detail="Not authorized to view these records")
    elif current_user.role not in ["admin", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    records = db.query(Record).filter(Record.doctor_id == doctor_id).order_by(Record.created_at.desc()).all()
    return records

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
    
    user_role = get_user_role_string(current_user)
    
    if user_role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient profile not found")
        
        # Get consultation records
        consultation_query = db.query(Record).options(
            joinedload(Record.doctor).joinedload(Doctor.user)
        ).filter(Record.patient_id == patient.id)
        
        # Get emergency records
        emergency_query = db.query(EmergencyAlert).filter(EmergencyAlert.patient_id == patient.id)
        
        # Apply filters to consultation records
        if search:
            consultation_query = consultation_query.filter(
                or_(
                    Record.symptoms.ilike(f"%{search}%"),
                    Record.diagnosis.ilike(f"%{search}%"),
                    Record.notes.ilike(f"%{search}%"),
                    Record.prescriptions.ilike(f"%{search}%")
                )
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
            for record in consultations:
                all_records.append({
                    "id": record.id,
                    "type": "consultation",
                    "date": record.created_at,
                    "doctor_name": record.doctor.user.name if record.doctor else "Unknown",
                    "doctor_specialization": record.doctor.specialization if record.doctor else "General",
                    "summary": record.diagnosis or record.symptoms[:100] + "..." if len(record.symptoms) > 100 else record.symptoms,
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
            for alert in emergencies:
                assigned_doctor = None
                if alert.doctor_id:
                    doctor = db.query(Doctor).options(joinedload(Doctor.user)).filter(Doctor.id == alert.doctor_id).first()
                    assigned_doctor = doctor.user.name if doctor else "Unknown"
                
                all_records.append({
                    "id": alert.id,
                    "type": "emergency",
                    "date": alert.created_at,
                    "doctor_name": assigned_doctor or "Unassigned",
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
        
        return {
            "records": paginated_records,
            "total": total_records,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total_records
        }
        
    elif user_role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor profile not found")
        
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
        
        formatted_records = []
        for record in records:
            formatted_records.append({
                "id": record.id,
                "type": "consultation" if not record.is_emergency else "emergency",
                "date": record.created_at,
                "patient_name": record.patient.user.name if record.patient else "Unknown",
                "summary": record.diagnosis or record.symptoms[:100] + "..." if len(record.symptoms) > 100 else record.symptoms,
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
            "has_more": offset + limit < total_records
        }
    else:
        raise HTTPException(status_code=403, detail="Only patients and doctors can access this endpoint")

@router.get("/{record_id}", response_model=RecordResponse)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    record = db.query(Record).filter(Record.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    # Check authorization
    if current_user.role == "patient":
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if not patient or record.patient_id != patient.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this record")
    elif current_user.role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor or record.doctor_id != doctor.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this record")
    elif current_user.role not in ["admin", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return record

@router.post("/", response_model=RecordResponse)
def create_record(
    record: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["doctor", "admin"]:
        raise HTTPException(status_code=403, detail="Only doctors can create records")
    
    # If current user is a doctor, ensure they can only create records for themselves
    if current_user.role == "doctor":
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor or record.doctor_id != doctor.id:
            raise HTTPException(status_code=403, detail="Doctors can only create records for themselves")
    
    # Verify patient and doctor exist
    patient = db.query(Patient).filter(Patient.id == record.patient_id).first()
    doctor = db.query(Doctor).filter(Doctor.id == record.doctor_id).first()
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    db_record = Record(**record.dict())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@router.get("/emergency/recent")
def get_recent_emergency_records(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "doctor", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized to view emergency records")
    
    since_date = datetime.utcnow() - timedelta(days=days)
    records = db.query(Record).filter(
        Record.is_emergency == True,
        Record.created_at >= since_date
    ).order_by(Record.created_at.desc()).all()
    
    return records

@router.get("/analytics/trends")
def get_health_trends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "gov_official"]:
        raise HTTPException(status_code=403, detail="Not authorized to view analytics")
    
    from sqlalchemy import func, extract
    
    # Monthly consultation trends
    monthly_trends = db.query(
        extract('year', Record.created_at).label('year'),
        extract('month', Record.created_at).label('month'),
        func.count(Record.id).label('consultation_count')
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    # Common symptoms analysis
    # This is a simplified version - in production, you'd want better text analysis
    symptom_keywords = ['fever', 'cough', 'headache', 'pain', 'nausea', 'fatigue', 'breathing']
    symptom_counts = {}
    
    for keyword in symptom_keywords:
        count = db.query(func.count(Record.id)).filter(
            Record.symptoms.ilike(f'%{keyword}%')
        ).scalar()
        symptom_counts[keyword] = count
    
    # Emergency vs regular consultations
    emergency_count = db.query(func.count(Record.id)).filter(Record.is_emergency == True).scalar()
    regular_count = db.query(func.count(Record.id)).filter(Record.is_emergency == False).scalar()
    
    return {
        "monthly_trends": [
            {
                "year": int(trend[0]) if trend[0] else 0,
                "month": int(trend[1]) if trend[1] else 0,
                "consultations": trend[2]
            } for trend in monthly_trends
        ],
        "common_symptoms": symptom_counts,
        "consultation_types": {
            "emergency": emergency_count,
            "regular": regular_count
        }
    }

@router.get("/sync/offline")
def get_offline_sync_data(
    last_sync: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get records for offline synchronization"""
    if current_user.role != "patient":
        raise HTTPException(status_code=403, detail="Only patients can sync offline data")
    
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    query = db.query(Record).filter(Record.patient_id == patient.id)
    
    if last_sync:
        query = query.filter(Record.created_at > last_sync)
    
    records = query.order_by(Record.created_at.desc()).limit(50).all()
    
    return {
        "records": records,
        "sync_timestamp": datetime.utcnow(),
        "total_count": len(records)
    }
