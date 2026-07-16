from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, List

from database import engine, get_db
from models import Base
import schemas
import service

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Clinic Management API")

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=400,
        content={"detail": "Database error: Unique constraint or Foreign Key violation"}
    )

@app.post("/clinics", response_model=schemas.ClinicResponse, status_code=201)
def create_clinic(clinic: schemas.ClinicCreate, db: Session = Depends(get_db)):
    return service.create_clinic(db, clinic)

@app.get("/clinics", response_model=schemas.PaginatedClinicResponse, status_code=200)
def get_clinics(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    total, pages, clinics = service.get_clinics_paginated(db, page, limit, search)
    return schemas.PaginatedClinicResponse(total=total, pages=pages, data=clinics)

@app.get("/clinics/{clinic_id}", response_model=schemas.ClinicDetailResponse, status_code=200)
def get_clinic_by_id(clinic_id: int, db: Session = Depends(get_db)):
    clinic = service.get_clinic_by_id(db, clinic_id)
    if not clinic:
        raise HTTPException(status_code=404, detail="Clinic not found")
    return clinic

@app.post("/doctors", response_model=schemas.DoctorResponse, status_code=201)
def create_doctor(doctor: schemas.DoctorCreate, db: Session = Depends(get_db)):
    clinic = service.get_clinic_by_id(db, doctor.clinic_id)
    if not clinic:
        raise HTTPException(status_code=400, detail="Clinic ID not found")
    try:
        return service.create_doctor(db, doctor)
    except Exception:
        raise HTTPException(status_code=400, detail="Doctor Code exists or data error")

@app.get("/doctors", response_model=List[schemas.DoctorResponse], status_code=200)
def get_doctors_by_clinic(clinic_id: int, db: Session = Depends(get_db)):
    return service.get_doctors_by_clinic(db, clinic_id)

@app.get("/doctors/{doctor_id}", response_model=schemas.DoctorResponse, status_code=200)
def get_doctor_by_id(doctor_id: int, db: Session = Depends(get_db)):
    doctor = service.get_doctor_by_id(db, doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor

@app.patch("/doctors/{doctor_id}", response_model=schemas.DoctorResponse, status_code=200)
def update_doctor(doctor_id: int, doctor_update: schemas.DoctorUpdate, db: Session = Depends(get_db)):
    if doctor_update.clinic_id is not None:
        clinic = service.get_clinic_by_id(db, doctor_update.clinic_id)
        if not clinic:
            raise HTTPException(status_code=400, detail="Clinic ID not found")
    try:
        doctor = service.update_doctor(db, doctor_id, doctor_update)
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor not found")
        return doctor
    except Exception:
        raise HTTPException(status_code=400, detail="Data update error")

@app.delete("/licenses/{license_id}", status_code=200)
def delete_license(license_id: int, db: Session = Depends(get_db)):
    success = service.delete_license(db, license_id)
    if not success:
        raise HTTPException(status_code=404, detail="License not found")
    return {"message": "Deleted"}