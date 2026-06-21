import re
from typing import Dict, Any, List, Optional, Tuple


class LeadScorer:
    POSITIVE_INDUSTRIES = {
        "consulting", "marketing", "recruitment", "accounting", "law firm",
        "real estate", "property management", "medical clinic", "dental clinic",
        "training institution", "private school", "logistics", "warehousing",
        "hospitality", "software", "technology startup", "fintech", "e-commerce",
    }

    EXCLUDED_INDUSTRIES = {
        "government", "ministry", "county government", "state corporation",
        "public hospital", "public university", "political organization",
        "parastatal", "embassy", "ngo",
    }

    PRIORITY_LOCATIONS = {
        "westlands", "kilimani", "lavington", "ngong road", "karen",
        "langata", "ngong", "rongai", "ruiru", "thika", "syokimau",
        "mlolongo", "athi river",
    }

    PROCUREMENT_KEYWORDS = [
        "procurement portal", "vendor registration", "supplier registration",
        "tender portal", "rfq portal", "request for quotation",
        "tendersure", "tendersoko", "ifmis", "supplier portal",
        "e-procurement", "government tender", "public procurement",
        "tender notice", "open tender", "bid document",
    ]

    def __init__(self):
        self.weights = {
            "industry_fit": 20,
            "location_priority": 10,
            "founding_year": 15,
            "employee_count": 15,
            "growth_signals": 15,
            "technology_signals": 10,
            "procurement_penalty": -30,
            "exclusion_industry": -50,
            "founder_visibility": 5,
            "description_signals": 10,
        }

    def calculate_score(self, company_data: Dict[str, Any]) -> Tuple[float, str, Dict[str, Any]]:
        breakdown = {}
        rationale_parts = []

        industry_score = self._score_industry(company_data.get("industry", ""))
        breakdown["industry_fit"] = industry_score
        if industry_score > 0:
            rationale_parts.append(f"Industry '{company_data.get('industry')}' is a target vertical (+{industry_score})")

        location_score = self._score_location(company_data.get("location", ""))
        breakdown["location_priority"] = location_score
        if location_score > 0:
            rationale_parts.append(f"Location '{company_data.get('location')}' is a priority area (+{location_score})")

        founding_score = self._score_founding_year(company_data.get("year_founded"))
        breakdown["founding_year"] = founding_score
        if founding_score != 0:
            rationale_parts.append(f"Founded {company_data.get('year_founded')} (+{founding_score})" if founding_score > 0 else f"Founded {company_data.get('year_founded')} ({founding_score})")

        employee_score = self._score_employee_count(
            company_data.get("employee_estimate"),
            company_data.get("employee_range_min"),
            company_data.get("employee_range_max"),
        )
        breakdown["employee_count"] = employee_score
        if employee_score != 0:
            rationale_parts.append(f"Employee count scores ({employee_score})")

        growth_score = self._score_growth_signals(company_data.get("growth_signals", []))
        breakdown["growth_signals"] = growth_score
        if growth_score > 0:
            rationale_parts.append(f"Growth signals detected (+{growth_score})")

        tech_score = self._score_technology_signals(company_data.get("technology_signals", []))
        breakdown["technology_signals"] = tech_score
        if tech_score > 0:
            rationale_parts.append(f"Technology adoption signals (+{tech_score})")

        procurement_penalty = self._score_procurement_signals(company_data.get("procurement_signals", []))
        breakdown["procurement_penalty"] = procurement_penalty
        if procurement_penalty < 0:
            rationale_parts.append(f"Procurement dependency detected ({procurement_penalty})")

        exclusion_penalty = self._check_exclusion(company_data.get("industry", ""), company_data.get("description", ""))
        breakdown["exclusion_industry"] = exclusion_penalty
        if exclusion_penalty < 0:
            rationale_parts.append(f"Exclusion criteria matched ({exclusion_penalty})")

        founder_score = self._score_founder_visibility(company_data)
        breakdown["founder_visibility"] = founder_score

        description_score = self._score_description(company_data.get("description", ""))
        breakdown["description_signals"] = description_score
        if description_score > 0:
            rationale_parts.append(f"Description contains positive signals (+{description_score})")

        total = sum(breakdown.values())
        total = max(0, min(100, total))

        if total >= 70:
            rating = "Hot Lead"
        elif total >= 50:
            rating = "Warm Lead"
        elif total >= 30:
            rating = "Lukewarm Lead"
        else:
            rating = "Cold Lead"

        rationale = f"Score: {total:.0f}/100 - {rating}. " + ". ".join(rationale_parts)
        if not rationale_parts:
            rationale = f"Score: {total:.0f}/100 - {rating}. Limited data available for scoring."

        return total, rationale, breakdown

    def _score_industry(self, industry: str) -> float:
        if not industry:
            return 0
        industry_lower = industry.lower().strip()
        for excluded in self.EXCLUDED_INDUSTRIES:
            if excluded in industry_lower:
                return self.weights["exclusion_industry"]
        for positive in self.POSITIVE_INDUSTRIES:
            if positive in industry_lower:
                return self.weights["industry_fit"]
        if any(kw in industry_lower for kw in ["tech", "digital", "it ", "telecom"]):
            return 10
        return 5

    def _score_location(self, location: str) -> float:
        if not location:
            return 0
        location_lower = location.lower().strip()
        for priority in self.PRIORITY_LOCATIONS:
            if priority in location_lower:
                return self.weights["location_priority"]
        if "nairobi" in location_lower:
            return 5
        return 2

    def _score_founding_year(self, year: Optional[int]) -> float:
        if not year or year < 1900:
            return 0
        import datetime
        current_year = datetime.datetime.now().year
        age = current_year - year
        if age <= 2:
            return self.weights["founding_year"]
        elif age <= 5:
            return self.weights["founding_year"] * 0.8
        elif age <= 8:
            return self.weights["founding_year"] * 0.5
        elif age <= 15:
            return self.weights["founding_year"] * 0.2
        else:
            return -5

    def _score_employee_count(self, estimate: Optional[int], rmin: Optional[int], rmax: Optional[int]) -> float:
        count = estimate or (rmax or 0 + rmin or 0) // 2 if (rmax or 0) > 0 else 0
        if not count:
            return 0
        if 5 <= count <= 30:
            return self.weights["employee_count"]
        elif 31 <= count <= 75:
            return self.weights["employee_count"] * 0.8
        elif 76 <= count <= 150:
            return self.weights["employee_count"] * 0.6
        elif 151 <= count <= 300:
            return 5
        elif count > 300:
            return -5
        else:
            return 0

    def _score_growth_signals(self, signals: List[str]) -> float:
        if not signals:
            return 0
        score = 0
        high_value = {"hiring", "new office", "expansion", "funding", "new branch"}
        medium_value = {"social media active", "website updated", "new product", "partnership"}
        for signal in signals:
            sl = signal.lower()
            if any(hv in sl for hv in high_value):
                score += 5
            elif any(mv in sl for mv in medium_value):
                score += 3
            else:
                score += 1
        return min(score, self.weights["growth_signals"])

    def _score_technology_signals(self, signals: List[str]) -> float:
        if not signals:
            return 0
        score = 0
        tech_keywords = {"website", "mobile app", "software", "crm", "erp", "cloud",
                         "e-commerce", "online booking", "digital", "it department"}
        for signal in signals:
            sl = signal.lower()
            if any(tk in sl for tk in tech_keywords):
                score += 3
        return min(score, self.weights["technology_signals"])

    def _score_procurement_signals(self, signals: List[str]) -> float:
        if not signals:
            return 0
        combined = " ".join(signals).lower()
        for kw in self.PROCUREMENT_KEYWORDS:
            if kw in combined:
                return self.weights["procurement_penalty"]
        return 0

    def _check_exclusion(self, industry: str, description: str) -> float:
        combined = f"{industry or ''} {description or ''}".lower()
        for excluded in self.EXCLUDED_INDUSTRIES:
            if excluded in combined:
                return self.weights["exclusion_industry"]
        for kw in self.PROCUREMENT_KEYWORDS:
            if kw in combined:
                return self.weights["procurement_penalty"]
        return 0

    def _score_founder_visibility(self, data: Dict[str, Any]) -> float:
        score = 0
        if data.get("linkedin_url"):
            score += 2
        if data.get("description") and any(
            kw in data["description"].lower()
            for kw in ["founder", "ceo", "owner", "entrepreneur", "managed by"]
        ):
            score += 3
        return min(score, self.weights["founder_visibility"])

    def _score_description(self, description: Optional[str]) -> float:
        if not description:
            return 0
        desc_lower = description.lower()
        positive = {"growing", "expanding", "new office", "award", "innovation",
                    "technology", "digital", "modern", "leading", "fastest"}
        score = 0
        for kw in positive:
            if kw in desc_lower:
                score += 2
        return min(score, self.weights["description_signals"])

    def should_exclude(self, company_data: Dict[str, Any]) -> Tuple[bool, str]:
        industry = (company_data.get("industry") or "").lower()
        description = (company_data.get("description") or "").lower()
        procurement = " ".join(company_data.get("procurement_signals") or []).lower()
        combined = f"{industry} {description} {procurement}"

        for excluded in self.EXCLUDED_INDUSTRIES:
            if excluded in combined:
                return True, f"Industry matched exclusion: {excluded}"

        for kw in self.PROCUREMENT_KEYWORDS:
            if kw in combined:
                return True, f"Procurement keyword detected: {kw}"

        return False, ""
