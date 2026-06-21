from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class CompanyBase(BaseModel):
    company_name: str = Field(..., max_length=500)
    website: Optional[str] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    industry: Optional[str] = None
    sub_industry: Optional[str] = None
    location: Optional[str] = None
    county: Optional[str] = None
    priority_area: bool = False
    linkedin_url: Optional[str] = None
    facebook_url: Optional[str] = None
    instagram_url: Optional[str] = None
    employee_estimate: Optional[int] = None
    employee_range_min: Optional[int] = None
    employee_range_max: Optional[int] = None
    year_founded: Optional[int] = None
    description: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    company_name: Optional[str] = None
    website: Optional[str] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    industry: Optional[str] = None
    sub_industry: Optional[str] = None
    location: Optional[str] = None
    county: Optional[str] = None
    priority_area: Optional[bool] = None
    linkedin_url: Optional[str] = None
    facebook_url: Optional[str] = None
    instagram_url: Optional[str] = None
    employee_estimate: Optional[int] = None
    employee_range_min: Optional[int] = None
    employee_range_max: Optional[int] = None
    year_founded: Optional[int] = None
    description: Optional[str] = None
    is_excluded: Optional[bool] = None
    is_active: Optional[bool] = None


class CompanyResponse(CompanyBase):
    id: int
    growth_signals: List[str] = []
    procurement_signals: List[str] = []
    technology_signals: List[str] = []
    lead_score: float = 0.0
    score_rationale: Optional[str] = None
    score_breakdown: Dict[str, Any] = {}
    is_excluded: bool = False
    exclusion_reason: Optional[str] = None
    data_source: Optional[str] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CompanyList(BaseModel):
    items: List[CompanyResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
