from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Supplier, SupplierResponse, Procurement, MACReport, ProcurementStatus
from app.modules.price_analyzer import analyze_prices
from app.modules.report_generator import generate_excel_report

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.post("/analyze/{proc_id}")
async def analyze(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Procurement not found")
    
    suppliers_result = await db.execute(select(Supplier).where(Supplier.procurement_id == proc_id))
    suppliers = suppliers_result.scalars().all()
    
    responses_result = await db.execute(select(SupplierResponse).where(SupplierResponse.procurement_id == proc_id))
    responses = responses_result.scalars().all()
    
    if len(responses) < 2:
        raise HTTPException(400, "Need at least 2 supplier responses to analyze")
    
    sup_map = {s.id: s for s in suppliers}
    
    response_data = []
    for r in responses:
        sup = sup_map.get(r.supplier_id)
        response_data.append({
            "supplier_id": r.supplier_id,
            "supplier_name": sup.name if sup else "Unknown",
            "unit_price": r.unit_price,
            "quantity": r.quantity,
            "subtotal": r.subtotal,
            "delivery_cost": r.delivery_cost,
            "vat_amount": r.vat_amount,
            "total": r.total,
            "delivery_days": r.delivery_days,
            "warranty_years": r.warranty_years,
            "support_24_7": r.support_24_7,
            "payment_terms": r.payment_terms,
        })
    
    analysis = analyze_prices(response_data)
    
    # Delete existing report
    existing = await db.execute(select(MACReport).where(MACReport.procurement_id == proc_id))
    for old in existing.scalars().all():
        await db.delete(old)
    
    report = MACReport(
        procurement_id=proc_id,
        best_supplier_id=analysis.get("best_supplier_id"),
        savings_absolute=analysis.get("savings_absolute", 0),
        savings_percent=analysis.get("savings_percent", 0),
        report_data=analysis,
    )
    db.add(report)
    proc.status = ProcurementStatus.analyzed
    await db.commit()
    await db.refresh(report)
    
    return {"report_id": report.id, **analysis}

@router.get("/{proc_id}")
async def get_report(proc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(MACReport).where(MACReport.procurement_id == proc_id))
    report = result.scalars().first()
    if not report:
        raise HTTPException(404, "Report not found")
    return {
        "id": report.id,
        "procurement_id": report.procurement_id,
        "best_supplier_id": report.best_supplier_id,
        "savings_absolute": report.savings_absolute,
        "savings_percent": report.savings_percent,
        "report_data": report.report_data,
        "created_at": report.created_at,
    }

@router.get("/{proc_id}/download")
async def download_report(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await db.get(Procurement, proc_id)
    if not proc:
        raise HTTPException(404, "Not found")
    
    report_result = await db.execute(select(MACReport).where(MACReport.procurement_id == proc_id))
    report = report_result.scalars().first()
    if not report:
        raise HTTPException(404, "Report not found — run analysis first")
    
    suppliers_result = await db.execute(select(Supplier).where(Supplier.procurement_id == proc_id))
    suppliers = [{"id": s.id, "name": s.name, "city": s.city, "rating": s.rating} for s in suppliers_result.scalars().all()]
    
    proc_dict = {
        "object_name": proc.object_name,
        "purchase_id": proc.purchase_id,
        "delivery_location": proc.delivery_location,
        "delivery_terms": proc.delivery_terms,
        "payment_terms": proc.payment_terms,
        "okved_code": proc.okved_code,
        "okved_name": proc.okved_name,
    }
    
    excel_bytes = generate_excel_report(proc_dict, suppliers, [], report.report_data)
    
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=MAC_{proc_id}.xlsx"},
    )
