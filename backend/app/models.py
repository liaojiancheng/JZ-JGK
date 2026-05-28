from sqlalchemy import (
    Column, Integer, String, Float, Text, ForeignKey, DateTime, func
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Material(Base):
    __tablename__ = "materials"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    cas_no = Column(String(50))
    specification = Column(String(200))
    unit = Column(String(20))
    hazard_class = Column(String(50))


class InternalPrice(Base):
    __tablename__ = "internal_prices"
    id = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    supplier = Column(String(100))
    price = Column(Float, nullable=False)
    quantity = Column(Float)
    unit = Column(String(20))
    purchase_date = Column(String(20))
    contract_no = Column(String(50))
    source = Column(String(50))


class ExternalPrice(Base):
    __tablename__ = "external_prices"
    id = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)
    platform = Column(String(100))
    price = Column(Float, nullable=False)
    unit = Column(String(20))
    fetch_date = Column(String(20))
    source_type = Column(String(50))


class RawExternalItem(Base):
    __tablename__ = "raw_external_items"
    id = Column(Integer, primary_key=True)
    raw_name = Column(String(300))
    cas_hint = Column(String(50))
    raw_spec = Column(String(200))
    platform = Column(String(100))
    price = Column(Float)
    fetch_date = Column(String(20))
    match_status = Column(String(20), default="pending")


class MatchResult(Base):
    __tablename__ = "match_results"
    id = Column(Integer, primary_key=True)
    raw_item_id = Column(Integer, ForeignKey("raw_external_items.id"))
    material_id = Column(Integer, ForeignKey("materials.id"))
    match_score = Column(Float)
    match_method = Column(String(100))
    matched_at = Column(String(30))


class RawMaterialIndex(Base):
    __tablename__ = "raw_material_index"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True)
    unit = Column(String(50))
    base_price = Column(Float)
    current_price = Column(Float)
    trend = Column(String(20), default="stable")
    update_date = Column(String(20))


class RawMaterialHistory(Base):
    __tablename__ = "raw_material_history"
    id = Column(Integer, primary_key=True)
    raw_id = Column(Integer, ForeignKey("raw_material_index.id"))
    price = Column(Float)
    record_date = Column(String(20))


class CostModel(Base):
    __tablename__ = "cost_models"
    id = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("materials.id"), unique=True)
    formula_json = Column(Text)
    fixed_cost = Column(Float)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), default="viewer")
    created_at = Column(DateTime, server_default=func.now())
