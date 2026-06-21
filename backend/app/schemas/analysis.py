from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AnalysisRequest(BaseModel):
    company_id: int
    force_refresh: bool = False


class AnalysisResponse(BaseModel):
    id: int
    company_id: int
    ict_services_need: Optional[str] = None
    elv_services_need: Optional[str] = None
    decision_maker_type: Optional[str] = None
    decision_maker_estimated_role: Optional[str] = None
    outreach_strategy: Optional[str] = None
    project_opportunities: Optional[str] = None
    estimated_budget_range: Optional[str] = None
    sales_cycle_estimate: Optional[str] = None
    risk_factors: List[str] = []
    strengths: List[str] = []
    recommended_services: List[str] = []
    confidence_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class BulkAnalysisRequest(BaseModel):
    company_ids: List[int] = Field(..., max_length=50)
