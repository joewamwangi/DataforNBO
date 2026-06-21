from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)

    ict_services_need = Column(Text)
    elv_services_need = Column(Text)
    decision_maker_type = Column(String(300))
    decision_maker_estimated_role = Column(String(300))
    outreach_strategy = Column(Text)
    project_opportunities = Column(Text)
    estimated_budget_range = Column(String(200))
    sales_cycle_estimate = Column(String(200))
    risk_factors = Column(JSON, default=list)
    strengths = Column(JSON, default=list)
    recommended_services = Column(JSON, default=list)

    ai_model = Column(String(200))
    ai_prompt_tokens = Column(Integer)
    ai_completion_tokens = Column(Integer)
    raw_ai_response = Column(JSON, default=dict)

    confidence_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
