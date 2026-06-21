import re
import logging
from typing import Optional, List
from urllib.parse import urlparse
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_

from app.database import get_db
from app.models.company import Company
from app.models.analysis import Analysis
from app.models.crm import CRMRecord
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse, CompanyList
from app.services.scoring import LeadScorer
from app.services.scraper import CompanyScraper

router = APIRouter(prefix="/api/companies", tags=["Companies"])
logger = logging.getLogger(__name__)


@router.get("", response_model=CompanyList)
async def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    industry: Optional[str] = None,
    location: Optional[str] = None,
    county: Optional[str] = None,
    min_score: Optional[float] = None,
    max_score: Optional[float] = None,
    min_employees: Optional[int] = None,
    max_employees: Optional[int] = None,
    year_from: Optional[int] = None,
    year_to: Optional[int] = None,
    priority_area: Optional[bool] = None,
    is_excluded: Optional[bool] = None,
    is_active: Optional[bool] = None,
    sort_by: str = "lead_score",
    sort_order: str = "desc",
    db: AsyncSession = Depends(get_db),
):
    query = select(Company)

    if search:
        search_filter = or_(
            Company.company_name.ilike(f"%{search}%"),
            Company.industry.ilike(f"%{search}%"),
            Company.location.ilike(f"%{search}%"),
            Company.description.ilike(f"%{search}%"),
        )
        query = query.where(search_filter)

    if industry:
        query = query.where(Company.industry.ilike(f"%{industry}%"))
    if location:
        query = query.where(Company.location.ilike(f"%{location}%"))
    if county:
        query = query.where(Company.county.ilike(f"%{county}%"))
    if min_score is not None:
        query = query.where(Company.lead_score >= min_score)
    if max_score is not None:
        query = query.where(Company.lead_score <= max_score)
    if min_employees is not None:
        query = query.where(Company.employee_estimate >= min_employees)
    if max_employees is not None:
        query = query.where(Company.employee_estimate <= max_employees)
    if year_from is not None:
        query = query.where(Company.year_founded >= year_from)
    if year_to is not None:
        query = query.where(Company.year_founded <= year_to)
    if priority_area is not None:
        query = query.where(Company.priority_area == priority_area)
    if is_excluded is not None:
        query = query.where(Company.is_excluded == is_excluded)
    if is_active is not None:
        query = query.where(Company.is_active == is_active)

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    sort_column = getattr(Company, sort_by, Company.lead_score)
    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    companies = result.scalars().all()

    return CompanyList(
        items=[CompanyResponse.model_validate(c) for c in companies],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=-(-total // page_size),
    )


@router.get("/stats")
async def company_stats(db: AsyncSession = Depends(get_db)):
    total = await db.scalar(select(func.count(Company.id)))
    excluded = await db.scalar(select(func.count(Company.id)).where(Company.is_excluded == True))
    active = await db.scalar(select(func.count(Company.id)).where(Company.is_active == True))

    avg_score = await db.scalar(select(func.avg(Company.lead_score)))
    hot = await db.scalar(select(func.count(Company.id)).where(Company.lead_score >= 70))
    warm = await db.scalar(select(func.count(Company.id)).where(Company.lead_score >= 50, Company.lead_score < 70))

    industries = await db.execute(
        select(Company.industry, func.count(Company.id).label("count"))
        .group_by(Company.industry)
        .order_by(func.count(Company.id).desc())
        .limit(10)
    )

    locations = await db.execute(
        select(Company.location, func.count(Company.id).label("count"))
        .group_by(Company.location)
        .order_by(func.count(Company.id).desc())
        .limit(10)
    )

    return {
        "total_companies": total or 0,
        "active_companies": active or 0,
        "excluded_companies": excluded or 0,
        "average_score": round(float(avg_score or 0), 1),
        "hot_leads": hot or 0,
        "warm_leads": warm or 0,
        "top_industries": [{"name": r[0], "count": r[1]} for r in industries],
        "top_locations": [{"name": r[0], "count": r[1]} for r in locations],
    }


@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(company_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyResponse.model_validate(company)


@router.post("", response_model=CompanyResponse, status_code=201)
async def create_company(data: CompanyCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(
        select(Company).where(Company.company_name == data.company_name)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Company already exists")

    company = Company(**data.model_dump())
    db.add(company)
    await db.flush()

    scorer = LeadScorer()
    company_data = {
        "industry": company.industry,
        "location": company.location,
        "year_founded": company.year_founded,
        "employee_estimate": company.employee_estimate,
        "employee_range_min": company.employee_range_min,
        "employee_range_max": company.employee_range_max,
        "growth_signals": company.growth_signals or [],
        "technology_signals": company.technology_signals or [],
        "procurement_signals": company.procurement_signals or [],
        "description": company.description,
        "linkedin_url": company.linkedin_url,
    }

    is_excluded, reason = scorer.should_exclude(company_data)
    if is_excluded:
        company.is_excluded = True
        company.exclusion_reason = reason

    score, rationale, breakdown = scorer.calculate_score(company_data)
    company.lead_score = score
    company.score_rationale = rationale
    company.score_breakdown = breakdown

    await db.flush()
    await db.refresh(company)
    return CompanyResponse.model_validate(company)


@router.patch("/{company_id}", response_model=CompanyResponse)
async def update_company(company_id: int, data: CompanyUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(company, key, value)

    if any(k in update_data for k in ["industry", "location", "year_founded", "description"]):
        scorer = LeadScorer()
        company_data = {
            "industry": company.industry,
            "location": company.location,
            "year_founded": company.year_founded,
            "employee_estimate": company.employee_estimate,
            "employee_range_min": company.employee_range_min,
            "employee_range_max": company.employee_range_max,
            "growth_signals": company.growth_signals or [],
            "technology_signals": company.technology_signals or [],
            "procurement_signals": company.procurement_signals or [],
            "description": company.description,
            "linkedin_url": company.linkedin_url,
        }
        is_excluded, reason = scorer.should_exclude(company_data)
        company.is_excluded = is_excluded
        company.exclusion_reason = reason
        score, rationale, breakdown = scorer.calculate_score(company_data)
        company.lead_score = score
        company.score_rationale = rationale
        company.score_breakdown = breakdown

    await db.flush()
    await db.refresh(company)
    return CompanyResponse.model_validate(company)


@router.delete("/{company_id}", status_code=204)
async def delete_company(company_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    await db.delete(company)


@router.post("/discover", response_model=CompanyResponse)
async def discover_company(
    url: str = Query(..., description="Website URL to discover"),
    db: AsyncSession = Depends(get_db),
):
    scraper = CompanyScraper()
    scraped = await scraper.scrape_website(url)

    company_name = scraped.get("title", "").split("|")[0].split("-")[0].strip()
    if not company_name:
        company_name = urlparse(url).netloc.replace("www.", "").split(".")[0].capitalize()

    existing = await db.execute(
        select(Company).where(Company.website == url)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Company already exists from this URL")

    social_links = scraped.get("social_links", [])
    linkedin = next((l for l in social_links if "linkedin.com" in l.lower()), "")
    facebook = next((l for l in social_links if "facebook.com" in l.lower()), "")
    instagram = next((l for l in social_links if "instagram.com" in l.lower()), "")

    founding_year = None
    founding_info = scraped.get("founding_info", [])
    if founding_info:
        year_match = re.search(r"(\d{4})", founding_info[0])
        if year_match:
            founding_year = int(year_match.group(1))

    employee_estimate = None
    emp_indicators = scraped.get("employee_indicators", [])
    if emp_indicators:
        emp_match = re.search(r"(\d+)", emp_indicators[0])
        if emp_match:
            employee_estimate = int(emp_match.group(1))

    company = Company(
        company_name=company_name[:500],
        website=url,
        public_email=scraped.get("email", "")[:500],
        public_phone=scraped.get("phone", "")[:200],
        description=scraped.get("about_text", "")[:5000] or scraped.get("description", "")[:5000],
        linkedin_url=linkedin[:1000],
        facebook_url=facebook[:1000],
        instagram_url=instagram[:1000],
        growth_signals=scraped.get("growth_indicators", []),
        procurement_signals=scraped.get("procurement_indicators", []),
        technology_signals=scraped.get("tech_indicators", []),
        year_founded=founding_year,
        employee_estimate=employee_estimate,
        data_source="website_scrape",
        data_source_url=url,
        raw_data=scraped,
    )

    db.add(company)
    await db.flush()

    scorer = LeadScorer()
    company_data = {
        "industry": company.industry,
        "location": company.location,
        "year_founded": company.year_founded,
        "employee_estimate": company.employee_estimate,
        "growth_signals": company.growth_signals or [],
        "technology_signals": company.technology_signals or [],
        "procurement_signals": company.procurement_signals or [],
        "description": company.description,
        "linkedin_url": company.linkedin_url,
    }

    is_excluded, reason = scorer.should_exclude(company_data)
    if is_excluded:
        company.is_excluded = True
        company.exclusion_reason = reason

    score, rationale, breakdown = scorer.calculate_score(company_data)
    company.lead_score = score
    company.score_rationale = rationale
    company.score_breakdown = breakdown

    await db.flush()
    await db.refresh(company)
    return CompanyResponse.model_validate(company)
