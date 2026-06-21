from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, JSON, Index
from sqlalchemy.sql import func
from app.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(500), nullable=False, index=True)
    website = Column(String(1000))
    public_email = Column(String(500))
    public_phone = Column(String(200))
    industry = Column(String(300), index=True)
    sub_industry = Column(String(300))
    location = Column(String(500), index=True)
    county = Column(String(200), index=True)
    priority_area = Column(Boolean, default=False)

    linkedin_url = Column(String(1000))
    facebook_url = Column(String(1000))
    instagram_url = Column(String(1000))

    employee_estimate = Column(Integer)
    employee_range_min = Column(Integer)
    employee_range_max = Column(Integer)
    year_founded = Column(Integer, index=True)
    description = Column(Text)

    growth_signals = Column(JSON, default=list)
    procurement_signals = Column(JSON, default=list)
    technology_signals = Column(JSON, default=list)

    lead_score = Column(Float, default=0.0, index=True)
    score_rationale = Column(Text)
    score_breakdown = Column(JSON, default=dict)

    is_excluded = Column(Boolean, default=False)
    exclusion_reason = Column(Text)

    data_source = Column(String(200))
    data_source_url = Column(String(1000))
    raw_data = Column(JSON, default=dict)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("idx_company_score_industry", "lead_score", "industry"),
        Index("idx_company_location_score", "location", "lead_score"),
    )
