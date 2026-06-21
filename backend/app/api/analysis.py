import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.company import Company
from app.models.analysis import Analysis
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, BulkAnalysisRequest
from app.services.analyzer import AIAnalyzer

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])
logger = logging.getLogger(__name__)


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_company(request: AnalysisRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.id == request.company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    analyzer = AIAnalyzer()
    analysis = await analyzer.analyze_company(company, db, force_refresh=request.force_refresh)

    await db.flush()
    await db.refresh(analysis)
    return AnalysisResponse.model_validate(analysis)


@router.post("/analyze-bulk")
async def analyze_bulk(request: BulkAnalysisRequest, db: AsyncSession = Depends(get_db)):
    results = []
    analyzer = AIAnalyzer()

    for company_id in request.company_ids:
        result = await db.execute(select(Company).where(Company.id == company_id))
        company = result.scalar_one_or_none()
        if not company:
            continue

        analysis = await analyzer.analyze_company(company, db)
        results.append(AnalysisResponse.model_validate(analysis))

    await db.flush()

    return {
        "analyzed": len(results),
        "results": results,
    }


@router.get("/{company_id}", response_model=AnalysisResponse)
async def get_analysis(company_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Analysis).where(Analysis.company_id == company_id).order_by(Analysis.created_at.desc()).limit(1)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this company")
    return AnalysisResponse.model_validate(analysis)
