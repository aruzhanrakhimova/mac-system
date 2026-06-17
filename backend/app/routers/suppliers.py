from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Supplier, SupplierResponse, Procurement, ProcurementStatus
from app.schemas import SupplierResponseCreate, SupplierResponseRead

router = APIRouter(prefix="/api/suppliers", tags=["suppliers"])

@router.post("/{supplier_id}/response", response_model=SupplierResponseRead)
async def submit_response(supplier_id: int, data: SupplierResponseCreate, db: AsyncSession = Depends(get_db)):
    supplier = await db.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(404, "Supplier not found")
    
    quantity = (await db.get(Procurement, supplier.procurement_id)).quantity
    subtotal = data.unit_price * quantity
    delivery = data.delivery_cost
    subtotal_with_delivery = subtotal + delivery
    vat = subtotal_with_delivery * (data.vat_rate / 100) if hasattr(data, "vat_rate") else subtotal_with_delivery * 0.16
    total = subtotal_with_delivery + vat

    # Delete existing response if any
    existing = await db.execute(
        select(SupplierResponse).where(SupplierResponse.supplier_id == supplier_id)
    )
    for r in existing.scalars().all():
        await db.delete(r)

    response = SupplierResponse(
        supplier_id=supplier_id,
        procurement_id=supplier.procurement_id,
        unit_price=data.unit_price,
        quantity=quantity,
        subtotal=subtotal,
        delivery_cost=delivery,
        vat_rate=16,
        vat_amount=round(vat, 2),
        total=round(total, 2),
        delivery_days=data.delivery_days,
        warranty_years=data.warranty_years,
        support_24_7=data.support_24_7,
        payment_terms=data.payment_terms,
    )
    db.add(response)
    
    # Update procurement status
    proc = await db.get(Procurement, supplier.procurement_id)
    if proc and proc.status in (ProcurementStatus.rfq_sent, ProcurementStatus.suppliers_found):
        proc.status = ProcurementStatus.responses_received
    
    await db.commit()
    await db.refresh(response)
    return response

@router.get("/{supplier_id}/response")
async def get_response(supplier_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SupplierResponse).where(SupplierResponse.supplier_id == supplier_id)
    )
    return result.scalars().first()
