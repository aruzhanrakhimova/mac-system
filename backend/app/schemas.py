from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum

class ProcurementStatus(str, Enum):
    draft = "draft"
    classified = "classified"
    suppliers_found = "suppliers_found"
    rfq_sent = "rfq_sent"
    responses_received = "responses_received"
    analyzed = "analyzed"
    completed = "completed"

class ProcurementBase(BaseModel):
    title: str = ""
    purchase_id: str = ""
    object_name: str = ""
    quantity: float = 1
    unit: str = "штука"
    technical_requirements: Any = {}
    delivery_location: str = ""
    delivery_terms: str = "DDP"
    payment_terms: str = ""

class ProcurementRead(ProcurementBase):
    id: int
    okved_code: str = ""
    okved_name: str = ""
    status: ProcurementStatus
    created_at: datetime
    class Config:
        from_attributes = True

class SupplierBase(BaseModel):
    name: str
    bin: str = ""
    city: str = ""
    phone: str = ""
    email: str = ""
    rating: float = 0
    source: str = ""
    okved_match: str = ""

class SupplierRead(SupplierBase):
    id: int
    procurement_id: int
    class Config:
        from_attributes = True

class SupplierResponseCreate(BaseModel):
    unit_price: float
    delivery_cost: float = 0
    delivery_days: int = 30
    warranty_years: float = 1
    support_24_7: bool = False
    payment_terms: str = ""

class SupplierResponseRead(SupplierResponseCreate):
    id: int
    supplier_id: int
    procurement_id: int
    quantity: float
    subtotal: float
    vat_rate: float
    vat_amount: float
    total: float
    created_at: datetime
    class Config:
        from_attributes = True

class MACReportRead(BaseModel):
    id: int
    procurement_id: int
    best_supplier_id: Optional[int]
    savings_absolute: float
    savings_percent: float
    report_data: Any
    created_at: datetime
    class Config:
        from_attributes = True
