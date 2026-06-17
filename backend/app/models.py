from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, JSON, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class ProcurementStatus(str, enum.Enum):
    draft = "draft"
    classified = "classified"
    suppliers_found = "suppliers_found"
    rfq_sent = "rfq_sent"
    responses_received = "responses_received"
    analyzed = "analyzed"
    completed = "completed"

class Procurement(Base):
    __tablename__ = "procurements"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="")
    purchase_id = Column(String, default="")
    object_name = Column(String, default="")
    quantity = Column(Float, default=1)
    unit = Column(String, default="штука")
    technical_requirements = Column(JSON, default={})
    delivery_location = Column(String, default="")
    delivery_terms = Column(String, default="DDP")
    payment_terms = Column(String, default="")
    okved_code = Column(String, default="")
    okved_name = Column(String, default="")
    status = Column(SAEnum(ProcurementStatus), default=ProcurementStatus.draft)
    created_at = Column(DateTime, default=datetime.utcnow)

    suppliers = relationship("Supplier", back_populates="procurement", cascade="all, delete")
    responses = relationship("SupplierResponse", back_populates="procurement", cascade="all, delete")
    reports = relationship("MACReport", back_populates="procurement", cascade="all, delete")

class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(Integer, primary_key=True, index=True)
    procurement_id = Column(Integer, ForeignKey("procurements.id"))
    name = Column(String)
    bin = Column(String, default="")
    city = Column(String, default="")
    phone = Column(String, default="")
    email = Column(String, default="")
    rating = Column(Float, default=0)
    source = Column(String, default="")
    okved_match = Column(String, default="")

    procurement = relationship("Procurement", back_populates="suppliers")
    responses = relationship("SupplierResponse", back_populates="supplier", cascade="all, delete")

class SupplierResponse(Base):
    __tablename__ = "supplier_responses"
    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    procurement_id = Column(Integer, ForeignKey("procurements.id"))
    unit_price = Column(Float, default=0)
    quantity = Column(Float, default=1)
    subtotal = Column(Float, default=0)
    delivery_cost = Column(Float, default=0)
    vat_rate = Column(Float, default=16)
    vat_amount = Column(Float, default=0)
    total = Column(Float, default=0)
    delivery_days = Column(Integer, default=30)
    warranty_years = Column(Float, default=1)
    support_24_7 = Column(Boolean, default=False)
    payment_terms = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    supplier = relationship("Supplier", back_populates="responses")
    procurement = relationship("Procurement", back_populates="responses")

class MACReport(Base):
    __tablename__ = "mac_reports"
    id = Column(Integer, primary_key=True, index=True)
    procurement_id = Column(Integer, ForeignKey("procurements.id"))
    best_supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    savings_absolute = Column(Float, default=0)
    savings_percent = Column(Float, default=0)
    report_data = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    procurement = relationship("Procurement", back_populates="reports")
    best_supplier = relationship("Supplier")
