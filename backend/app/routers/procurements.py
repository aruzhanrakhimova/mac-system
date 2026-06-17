from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Procurement, ProcurementStatus, Supplier
from app.schemas import ProcurementRead
from app.modules.spec_parser import parse_specification
from app.modules.classifier import classify_okved
from app.modules.supplier_search import search_suppliers

router = APIRouter(prefix="/api/procurements", tags=["procurements"])

@router.post("", response_model=ProcurementRead)
async def upload_specification(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    content = await file.read()
    data = parse_specification(content, file.filename)
    proc = Procurement(**data)
    db.add(proc)
    await db.commit()
    await db.refresh(proc)
    return proc

@router.get("", response_model=list[ProcurementRead])
async def list_procurements(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Procurement).order_by(Procurement.created_at.desc()))
    return result.scalars().all()

@router.get("/{proc_id}", response_model=ProcurementRead)
async def get_procurement(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Not found")
    return proc

@router.post("/{proc_id}/classify", response_model=ProcurementRead)
async def classify_procurement(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Not found")
    
    tech_text = str(proc.technical_requirements) if proc.technical_requirements else ""
    result = classify_okved(proc.object_name, tech_text)
    
    proc.okved_code = result["okved_code"]
    proc.okved_name = result["okved_name"]
    proc.status = ProcurementStatus.classified
    await db.commit()
    await db.refresh(proc)
    return proc

@router.post("/{proc_id}/find-suppliers", response_model=ProcurementRead)
async def find_suppliers(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Not found")
    
    tech_text = str(proc.technical_requirements) if proc.technical_requirements else ""
    classification = classify_okved(proc.object_name, tech_text)
    suppliers_data = search_suppliers(proc.okved_code or classification["okved_code"], 
                                       classification["supplier_tag"])
    
    # Remove existing suppliers for this procurement
    existing = await db.execute(select(Supplier).where(Supplier.procurement_id == proc_id))
    for s in existing.scalars().all():
        await db.delete(s)
    
    for s in suppliers_data:
        supplier = Supplier(procurement_id=proc_id, **s)
        db.add(supplier)
    
    proc.status = ProcurementStatus.suppliers_found
    await db.commit()
    await db.refresh(proc)
    return proc

@router.put("/{proc_id}/status", response_model=ProcurementRead)
async def update_status(proc_id: int, status: ProcurementStatus, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Not found")
    proc.status = status
    await db.commit()
    await db.refresh(proc)
    return proc

@router.get("/{proc_id}/suppliers")
async def get_procurement_suppliers(proc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Supplier).where(Supplier.procurement_id == proc_id))
    return result.scalars().all()
