import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from datetime import date

from app.database import get_db
from app.models.crm import CRMRecord
from app.models.company import Company
from app.schemas.crm import CRMRecordCreate, CRMRecordUpdate, CRMRecordResponse, CRMList

router = APIRouter(prefix="/api/crm", tags=["CRM"])
logger = logging.getLogger(__name__)


@router.get("", response_model=CRMList)
async def list_crm_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    company_id: Optional[int] = None,
    follow_up_before: Optional[date] = None,
    follow_up_after: Optional[date] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(CRMRecord)

    if status:
        query = query.where(CRMRecord.status == status)
    if company_id:
        query = query.where(CRMRecord.company_id == company_id)
    if follow_up_before:
        query = query.where(CRMRecord.follow_up_date <= follow_up_before)
    if follow_up_after:
        query = query.where(CRMRecord.follow_up_date >= follow_up_after)
    if search:
        query = query.where(
            or_(
                CRMRecord.notes.ilike(f"%{search}%"),
                CRMRecord.next_action.ilike(f"%{search}%"),
            )
        )

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    query = query.order_by(CRMRecord.follow_up_date.asc().nullsfirst(), CRMRecord.updated_at.desc())
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    records = result.scalars().all()

    return CRMList(
        items=[CRMRecordResponse.model_validate(r) for r in records],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/stats")
async def crm_stats(db: AsyncSession = Depends(get_db)):
    total = await db.scalar(select(func.count(CRMRecord.id)))
    new = await db.scalar(select(func.count(CRMRecord.id)).where(CRMRecord.status == "new"))
    contacted = await db.scalar(select(func.count(CRMRecord.id)).where(CRMRecord.status == "contacted"))
    proposal = await db.scalar(select(func.count(CRMRecord.id)).where(CRMRecord.status == "proposal_sent"))
    won = await db.scalar(select(func.count(CRMRecord.id)).where(CRMRecord.status == "won"))
    lost = await db.scalar(select(func.count(CRMRecord.id)).where(CRMRecord.status == "lost"))

    follow_ups_today = await db.scalar(
        select(func.count(CRMRecord.id)).where(CRMRecord.follow_up_date == date.today())
    )

    return {
        "total_records": total or 0,
        "new": new or 0,
        "contacted": contacted or 0,
        "proposal_sent": proposal or 0,
        "won": won or 0,
        "lost": lost or 0,
        "follow_ups_today": follow_ups_today or 0,
    }


@router.get("/{record_id}", response_model=CRMRecordResponse)
async def get_crm_record(record_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CRMRecord).where(CRMRecord.id == record_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="CRM record not found")
    return CRMRecordResponse.model_validate(record)


@router.post("", response_model=CRMRecordResponse, status_code=201)
async def create_crm_record(data: CRMRecordCreate, db: AsyncSession = Depends(get_db)):
    company = await db.execute(select(Company).where(Company.id == data.company_id))
    if not company.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Company not found")

    existing = await db.execute(
        select(CRMRecord).where(CRMRecord.company_id == data.company_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="CRM record already exists for this company")

    record = CRMRecord(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return CRMRecordResponse.model_validate(record)


@router.patch("/{record_id}", response_model=CRMRecordResponse)
async def update_crm_record(record_id: int, data: CRMRecordUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CRMRecord).where(CRMRecord.id == record_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="CRM record not found")

    update_data = data.model_dump(exclude_unset=True)

    if "status" in update_data:
        status = update_data["status"]
        if status == "contacted" and not record.contacted:
            record.contacted = date.today()
            record.outreach_count = (record.outreach_count or 0) + 1
            record.last_outreach = date.today()
        elif status == "proposal_sent":
            record.proposal_sent = date.today()
        elif status == "won":
            record.won = date.today()
        elif status == "lost":
            record.lost = date.today()

    for key, value in update_data.items():
        setattr(record, key, value)

    await db.flush()
    await db.refresh(record)
    return CRMRecordResponse.model_validate(record)


@router.delete("/{record_id}", status_code=204)
async def delete_crm_record(record_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CRMRecord).where(CRMRecord.id == record_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="CRM record not found")
    await db.delete(record)
