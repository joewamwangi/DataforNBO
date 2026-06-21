from sqlalchemy import Column, Integer, String, Text, DateTime, Date, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class CRMRecord(Base):
    __tablename__ = "crm_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)

    status = Column(String(50), default="new", index=True)
    contacted = Column(Date)
    follow_up_date = Column(Date, index=True)
    proposal_sent = Column(Date)
    won = Column(Date)
    lost = Column(Date)
    lost_reason = Column(Text)

    assigned_to = Column(String(300))
    notes = Column(Text)
    tags = Column(JSON, default=list)
    custom_fields = Column(JSON, default=dict)

    outreach_count = Column(Integer, default=0)
    last_outreach = Column(Date)
    next_action = Column(String(500))
    estimated_value = Column(Float)
    probability = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
