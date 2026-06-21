import json
import logging
from typing import Dict, Any, Optional, List
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.config import settings
from app.models.company import Company
from app.models.analysis import Analysis

logger = logging.getLogger(__name__)


class AIAnalyzer:
    ANALYSIS_PROMPT = """You are an expert ICT/ELV sales intelligence analyst for the Kenyan market.

Analyze the following company and provide strategic insights for selling ICT (Information Communication Technology) and ELV (Extra Low Voltage) services.

Company Data:
- Name: {company_name}
- Industry: {industry}
- Location: {location}
- Employees: {employee_count}
- Founded: {year_founded}
- Description: {description}
- Growth Signals: {growth_signals}
- Technology Signals: {technology_signals}
- Procurement Signals: {procurement_signals}

Provide your analysis in the following JSON format (only output valid JSON, no other text):
{{
    "ict_services_need": "Why this company may need ICT services (networking, IP telephony, managed IT, etc.)",
    "elv_services_need": "Why this company may need ELV services (CCTV, access control, meeting room systems, etc.)",
    "decision_maker_type": "Founder-led / Owner-manager / Department Head / IT Manager / Procurement Team",
    "decision_maker_estimated_role": "Estimated specific job title of decision maker",
    "outreach_strategy": "Recommended approach to reach and engage this prospect",
    "project_opportunities": "Specific project types this company likely needs",
    "estimated_budget_range": "Estimated budget range in KES for typical projects",
    "sales_cycle_estimate": "Short (1-4 weeks) / Medium (1-3 months) / Long (3-6 months)",
    "risk_factors": ["List of potential risks or objections"],
    "strengths": ["List of positive factors for closing"],
    "recommended_services": ["Specific services to pitch first"],
    "confidence_score": 0.85
}}
"""

    def __init__(self):
        self.client = None
        if settings.NVIDIA_API_KEY:
            self.client = AsyncOpenAI(
                api_key=settings.NVIDIA_API_KEY,
                base_url=settings.NVIDIA_API_URL,
            )
        else:
            logger.warning("NVIDIA_API_KEY not set. AI analysis will use rule-based fallback.")

    async def analyze_company(self, company: Company, db: AsyncSession, force_refresh: bool = False) -> Analysis:
        if not force_refresh:
            existing = await self._get_existing_analysis(company.id, db)
            if existing:
                return existing

        if self.client:
            analysis_data = await self._ai_analysis(company)
        else:
            analysis_data = self._rule_based_analysis(company)

        analysis = Analysis(
            company_id=company.id,
            **analysis_data,
        )
        db.add(analysis)
        await db.flush()
        return analysis

    async def _ai_analysis(self, company: Company) -> Dict[str, Any]:
        try:
            prompt = self.ANALYSIS_PROMPT.format(
                company_name=company.company_name or "Unknown",
                industry=company.industry or "Unknown",
                location=company.location or "Unknown",
                employee_count=company.employee_estimate or "Unknown",
                year_founded=company.year_founded or "Unknown",
                description=company.description or "No description available",
                growth_signals=json.dumps(company.growth_signals or []),
                technology_signals=json.dumps(company.technology_signals or []),
                procurement_signals=json.dumps(company.procurement_signals or []),
            )

            response = await self.client.chat.completions.create(
                model=settings.NVIDIA_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=2000,
            )

            content = response.choices[0].message.content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1].rsplit("\n", 1)[0] if "```" in content else content
                content = content.replace("```json", "").replace("```", "").strip()

            result = json.loads(content)
            result["ai_model"] = settings.NVIDIA_MODEL
            result["ai_prompt_tokens"] = response.usage.prompt_tokens if response.usage else 0
            result["ai_completion_tokens"] = response.usage.completion_tokens if response.usage else 0
            result["raw_ai_response"] = {"raw": content}

            return result

        except Exception as e:
            logger.error(f"AI analysis failed for {company.company_name}: {e}")
            return self._rule_based_analysis(company)

    def _rule_based_analysis(self, company: Company) -> Dict[str, Any]:
        industry_lower = (company.industry or "").lower()
        desc_lower = (company.description or "").lower()
        employee_count = company.employee_estimate or 0

        ict_need = self._determine_ict_need(industry_lower, desc_lower, employee_count)
        elv_need = self._determine_elv_need(industry_lower, desc_lower, employee_count)
        decision_maker = self._determine_decision_maker(employee_count)
        role = self._estimate_role(industry_lower, employee_count)
        strategy = self._outreach_strategy(industry_lower, employee_count)
        opportunities = self._project_opportunities(industry_lower)
        budget = self._estimate_budget(employee_count)
        sales_cycle = "Short (1-4 weeks)" if employee_count < 20 else "Medium (1-3 months)" if employee_count < 100 else "Long (3-6 months)"
        confidence = 0.5 if employee_count else 0.3

        return {
            "ict_services_need": ict_need,
            "elv_services_need": elv_need,
            "decision_maker_type": decision_maker,
            "decision_maker_estimated_role": role,
            "outreach_strategy": strategy,
            "project_opportunities": opportunities,
            "estimated_budget_range": budget,
            "sales_cycle_estimate": sales_cycle,
            "risk_factors": self._risk_factors(employee_count, industry_lower),
            "strengths": self._strengths(employee_count, industry_lower),
            "recommended_services": self._recommended_services(industry_lower),
            "confidence_score": confidence,
            "ai_model": "rule-based-fallback",
        }

    def _determine_ict_need(self, industry: str, desc: str, employees: int) -> str:
        if employees > 20:
            return "Growing company likely needs structured IT support, networking upgrades, and managed IT services to maintain productivity."
        if any(kw in industry for kw in ["tech", "software", "digital"]):
            return "Tech-focused company requires robust networking, reliable internet infrastructure, and IT support."
        if any(kw in industry for kw in ["consulting", "accounting", "law", "recruitment"]):
            return "Professional services firm needs reliable IT infrastructure, data backup, and business continuity solutions."
        return "Company would benefit from basic IT assessment and structured technology setup."

    def _determine_elv_need(self, industry: str, desc: str, employees: int) -> str:
        if any(kw in industry for kw in ["real estate", "property", "logistics", "warehousing"]):
            return "Requires comprehensive CCTV surveillance, access control systems, and perimeter security."
        if any(kw in industry for kw in ["clinic", "medical", "dental", "school", "training"]):
            return "Needs access control for security, CCTV for safety compliance, and meeting room systems."
        if any(kw in industry for kw in ["hospitality", "marketing", "consulting"]):
            return "Would benefit from modern meeting room systems, video conferencing setup, and access control."
        return "Standard ELV needs: CCTV, access control, and structured cabling for office security."

    def _determine_decision_maker(self, employees: int) -> str:
        if employees < 10:
            return "Founder-led"
        elif employees < 30:
            return "Owner-manager"
        elif employees < 100:
            return "Department Head"
        else:
            return "IT Manager / Procurement Team"

    def _estimate_role(self, industry: str, employees: int) -> str:
        roles = {
            "consulting": "Managing Partner",
            "law": "Managing Partner",
            "accounting": "Managing Partner",
            "real estate": "Director of Operations",
            "property": "Facilities Manager",
            "logistics": "Operations Director",
            "warehousing": "Warehouse Manager",
            "clinic": "Practice Manager",
            "dental": "Practice Manager",
            "school": "School Administrator",
            "training": "Training Director",
            "hospitality": "General Manager",
            "technology": "CTO / IT Manager",
            "software": "CTO",
            "marketing": "Managing Director",
        }
        for key, role in roles.items():
            if key in industry:
                return role
        return "Director of Operations" if employees > 20 else "Owner / Founder"

    def _outreach_strategy(self, industry: str, employees: int) -> str:
        if employees < 10:
            return "Direct founder outreach via LinkedIn or phone. Personalized message about helping small businesses with technology."
        elif employees < 50:
            return "Email + LinkedIn sequence targeting operations manager. Offer free IT assessment or security audit."
        else:
            return "Multi-channel approach: email, LinkedIn, and phone. Target department head with case studies and ROI analysis."

    def _project_opportunities(self, industry: str) -> str:
        opportunities = {
            "consulting": "Office networking setup, meeting room AV, managed IT services",
            "law": "Secure networking, data protection, meeting room systems, access control",
            "accounting": "Server setup, backup solutions, networking, IT support",
            "real estate": "CCTV installation, access control, structured cabling for new developments",
            "property": "Security systems, access control, CCTV maintenance, intercom systems",
            "logistics": "Warehouse CCTV, access control, fleet tracking integration, networking",
            "warehousing": "Perimeter security, CCTV, access control, fire alarm systems",
            "clinic": "Access control, CCTV, patient data network, call center setup",
            "dental": "Clinic networking, digital X-ray network, patient management system setup",
            "school": "Campus-wide CCTV, access control, computer lab networking, intercom",
            "hospitality": "Hotel CCTV, meeting room AV, access control, guest WiFi, IP telephony",
            "technology": "Server room setup, structured cabling, UPS, cooling, network infrastructure",
            "software": "Office networking, cloud connectivity, meeting room systems, IT support",
            "marketing": "Creative studio networking, meeting room systems, NAS setup, IT support",
        }
        for key, opp in opportunities.items():
            if key in industry:
                return opp
        return "Office IT setup, networking, security systems assessment and installation"

    def _estimate_budget(self, employees: int) -> str:
        if employees < 10:
            return "KES 100,000 - 500,000"
        elif employees < 30:
            return "KES 500,000 - 2,000,000"
        elif employees < 100:
            return "KES 2,000,000 - 10,000,000"
        else:
            return "KES 10,000,000+"

    def _risk_factors(self, employees: int, industry: str) -> List[str]:
        risks = []
        if employees < 5:
            risks.append("Very small company may have limited budget")
        if any(kw in industry for kw in ["startup", "new"]):
            risks.append("May not prioritize ICT/ELV spending")
        risks.append("Price sensitivity common in Kenyan SME market")
        return risks

    def _strengths(self, employees: int, industry: str) -> List[str]:
        strengths = []
        if 5 <= employees <= 150:
            strengths.append("Ideal SME size for ICT/ELV services")
        if any(kw in industry for kw in ["tech", "digital", "software"]):
            strengths.append("Technologically aware prospect")
        if any(kw in industry for kw in ["real estate", "property", "logistics"]):
            strengths.append("High need for security and surveillance systems")
        return strengths

    def _recommended_services(self, industry: str) -> List[str]:
        base = ["IT Assessment & Audit", "Structured Cabling", "Network Setup"]
        if any(kw in industry for kw in ["real estate", "property", "logistics", "warehousing"]):
            base.extend(["CCTV Installation", "Access Control Systems"])
        if any(kw in industry for kw in ["consulting", "law", "accounting", "marketing"]):
            base.extend(["Meeting Room Systems", "Managed IT Services"])
        if any(kw in industry for kw in ["clinic", "dental", "medical"]):
            base.extend(["Access Control", "IP Telephony"])
        if any(kw in industry for kw in ["school", "training"]):
            base.extend(["Campus Networking", "CCTV", "Intercom Systems"])
        if any(kw in industry for kw in ["hospitality"]):
            base.extend(["Guest WiFi", "IPTV", "Meeting Room AV"])
        return list(dict.fromkeys(base))

    async def _get_existing_analysis(self, company_id: int, db: AsyncSession) -> Optional[Analysis]:
        result = await db.execute(
            select(Analysis).where(Analysis.company_id == company_id).order_by(Analysis.created_at.desc()).limit(1)
        )
        return result.scalar_one_or_none()
