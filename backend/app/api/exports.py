import logging
from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.company import Company
from app.models.analysis import Analysis
from app.services.exports import ExportService

router = APIRouter(prefix="/api/exports", tags=["Exports"])
logger = logging.getLogger(__name__)


async def fetch_companies(db: AsyncSession, company_ids: Optional[str] = None) -> list:
    query = select(Company).where(Company.is_excluded == False, Company.is_active == True)

    if company_ids:
        ids = [int(i.strip()) for i in company_ids.split(",") if i.strip()]
        if ids:
            query = query.where(Company.id.in_(ids))

    query = query.order_by(Company.lead_score.desc())
    result = await db.execute(query)
    companies = result.scalars().all()

    data = []
    for company in companies:
        company_dict = {
            "id": company.id,
            "company_name": company.company_name,
            "website": company.website,
            "public_email": company.public_email,
            "public_phone": company.public_phone,
            "industry": company.industry,
            "location": company.location,
            "county": company.county,
            "linkedin_url": company.linkedin_url,
            "facebook_url": company.facebook_url,
            "instagram_url": company.instagram_url,
            "employee_estimate": company.employee_estimate,
            "year_founded": company.year_founded,
            "description": company.description,
            "lead_score": company.lead_score,
            "growth_signals": company.growth_signals,
            "technology_signals": company.technology_signals,
            "procurement_signals": company.procurement_signals,
            "is_excluded": company.is_excluded,
            "score_rationale": company.score_rationale,
        }
        analysis_result = await db.execute(
            select(Analysis).where(Analysis.company_id == company.id).order_by(Analysis.created_at.desc()).limit(1)
        )
        analysis = analysis_result.scalar_one_or_none()
        if analysis:
            company_dict["analysis"] = {
                "ict_services_need": analysis.ict_services_need,
                "elv_services_need": analysis.elv_services_need,
                "decision_maker_type": analysis.decision_maker_type,
                "outreach_strategy": analysis.outreach_strategy,
                "project_opportunities": analysis.project_opportunities,
                "confidence_score": analysis.confidence_score,
            }
        else:
            company_dict["analysis"] = None

        data.append(company_dict)

    return data


@router.get("/csv")
async def export_csv(
    include_analysis: bool = Query(False),
    company_ids: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    companies = await fetch_companies(db, company_ids)
    csv_content = ExportService.export_csv(companies, include_analysis)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=jtech_leads_export.csv"},
    )


@router.get("/excel")
async def export_excel(
    include_analysis: bool = Query(False),
    company_ids: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    companies = await fetch_companies(db, company_ids)
    excel_bytes = ExportService.export_excel(companies, include_analysis)

    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=jtech_leads_export.xlsx"},
    )


@router.get("/json")
async def export_json(
    company_ids: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    companies = await fetch_companies(db, company_ids)
    json_content = ExportService.export_json(companies)

    return Response(
        content=json_content,
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=jtech_leads_export.json"},
    )
