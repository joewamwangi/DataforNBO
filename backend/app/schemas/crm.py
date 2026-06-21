from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime


class CRMRecordBase(BaseModel):
    company_id: int
    status: str = "new"
    contacted: Optional[date] = None
    follow_up_date: Optional[date] = None
    proposal_sent: Optional[date] = None
    won: Optional[date] = None
    lost: Optional[date] = None
    lost_reason: Optional[str] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None
    tags: List[str] = []
    custom_fields: Dict[str, Any] = {}
    next_action: Optional[str] = None
    estimated_value: Optional[float] = None
    probability: Optional[int] = None


class CRMRecordCreate(CRMRecordBase):
    pass


class CRMRecordUpdate(BaseModel):
    status: Optional[str] = None
    contacted: Optional[date] = None
    follow_up_date: Optional[date] = None
    proposal_sent: Optional[date] = None
    won: Optional[date] = None
    lost: Optional[date] = None
    lost_reason: Optional[str] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    next_action: Optional[str] = None
    estimated_value: Optional[float] = None
    probability: Optional[int] = None


class CRMRecordResponse(CRMRecordBase):
    id: int
    outreach_count: int = 0
    last_outreach: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CRMList(BaseModel):
    items: List[CRMRecordResponse]
    total: int
    page: int
    page_size: int
