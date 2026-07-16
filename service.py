from sqlalchemy.orm import Session
from typing import Optional, Tuple, List
from models import Clinic, Doctor, License
from schemas import ClinicCreate, DoctorCreate, DoctorUpdate

def create_clinic(db: Session, clinic_data: ClinicCreate) -> Optional[Clinic]:
    try:
        db_clinic = Clinic(**clinic_data.model_dump())
        db.add(db_clinic)
        db.commit()
        db.refresh(db_clinic)
        return db_clinic
    except Exception:
        db.rollback()
        raise

def get_clinic_by_id(db: Session, clinic_id: int) -> Optional[Clinic]:
    return db.query(Clinic).filter(Clinic.id == clinic_id).first()

def create_doctor(db: Session, doctor_data: DoctorCreate) -> Optional[Doctor]:
    try:
        db_doctor = Doctor(**doctor_data.model_dump())
        db.add(db_doctor)
        db.commit()
        db.refresh(db_doctor)
        return db_doctor
    except Exception:
        db.rollback()
        raise

def get_doctor_by_id(db: Session, doctor_id: int) -> Optional[Doctor]:
    return db.query(Doctor).filter(Doctor.id == doctor_id).first()

def update_doctor(db: Session, doctor_id: int, doctor_update: DoctorUpdate) -> Optional[Doctor]:
    try:
        db_doctor = get_doctor_by_id(db, doctor_id)
        if not db_doctor:
            return None
        
        update_data = doctor_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_doctor, key, value)
        
        db.commit()
        db.refresh(db_doctor)
        return db_doctor
    except Exception:
        db.rollback()
        raise

def delete_license(db: Session, license_id: int) -> bool:
    try:
        db_license = db.query(License).filter(License.id == license_id).first()
        if not db_license:
            return False
        db.delete(db_license)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise

def get_clinics_paginated(db: Session, page: int, limit: int, search: Optional[str]) -> Tuple[int, int, List[Clinic]]:
    query = db.query(Clinic)
    if search:
        query = query.filter(Clinic.clinic_name.ilike(f"%{search}%"))
    
    total = query.count()
    pages = (total + limit - 1) // limit if limit > 0 else 1
    offset = (page - 1) * limit
    
    clinics = query.offset(offset).limit(limit).all()
    return total, pages, clinics

def get_doctors_by_clinic(db: Session, clinic_id: int) -> List[Doctor]:
    return db.query(Doctor).filter(Doctor.clinic_id == clinic_id).all()