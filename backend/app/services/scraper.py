import re
import logging
from typing import Dict, Any, Optional, List, Tuple
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
from app.config import settings

logger = logging.getLogger(__name__)


class CompanyScraper:
    def __init__(self):
        self.timeout = settings.SCRAPE_TIMEOUT
        self.max_retries = settings.MAX_RETRIES
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }

    async def scrape_website(self, url: str) -> Dict[str, Any]:
        result = {
            "title": "",
            "description": "",
            "email": "",
            "phone": "",
            "social_links": [],
            "about_text": "",
            "services": [],
            "employee_indicators": [],
            "founding_info": [],
            "growth_indicators": [],
            "procurement_indicators": [],
            "tech_indicators": [],
            "error": None,
        }

        if not url or not url.startswith(("http://", "https://")):
            result["error"] = "Invalid URL"
            return result

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                html = response.text
        except Exception as e:
            logger.warning(f"Failed to scrape {url}: {e}")
            result["error"] = str(e)
            return result

        try:
            soup = BeautifulSoup(html, "lxml")
        except Exception:
            soup = BeautifulSoup(html, "html.parser")

        result["title"] = self._extract_title(soup)
        result["description"] = self._extract_meta_description(soup)
        result["email"] = self._extract_email(html)
        result["phone"] = self._extract_phone(html)
        result["social_links"] = self._extract_social_links(soup, url)
        result["about_text"] = self._extract_about_text(soup)
        result["services"] = self._extract_services(soup)
        result["employee_indicators"] = self._find_employee_indicators(soup)
        result["founding_info"] = self._find_founding_info(soup)
        result["growth_indicators"] = self._find_growth_indicators(soup)
        result["procurement_indicators"] = self._find_procurement_indicators(soup, html)
        result["tech_indicators"] = self._find_tech_indicators(soup)

        return result

    async def search_google_business(self, company_name: str, location: str = "") -> Dict[str, Any]:
        result = {
            "rating": None,
            "reviews_count": None,
            "category": None,
            "website": None,
            "phone": None,
            "address": None,
            "hours": None,
            "description": None,
        }
        try:
            query = f"{company_name} {location} Kenya Google Business".replace(" ", "+")
            search_url = f"https://www.google.com/search?q={query}"
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(search_url, headers=self.headers)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")
                    rating_elem = soup.select_one(".Aq14fc")
                    if rating_elem:
                        result["rating"] = rating_elem.text
                    reviews_elem = soup.select_one(".hqzQac")
                    if reviews_elem:
                        result["reviews_count"] = reviews_elem.text
        except Exception as e:
            logger.debug(f"Google Business search failed for {company_name}: {e}")

        return result

    def _extract_title(self, soup: BeautifulSoup) -> str:
        title = soup.title.string if soup.title else ""
        return title.strip() if title else ""

    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            return meta["content"].strip()
        meta = soup.find("meta", attrs={"property": "og:description"})
        if meta and meta.get("content"):
            return meta["content"].strip()
        return ""

    def _extract_email(self, html: str) -> str:
        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", html)
        valid = [e for e in emails if not e.endswith((".png", ".jpg", ".jpeg", ".gif", ".css", ".js"))]
        return valid[0] if valid else ""

    def _extract_phone(self, html: str) -> str:
        patterns = [
            r"\+254\s?\d{2}\s?\d{3}\s?\d{4}",
            r"0\d{2}\s?\d{3}\s?\d{4}",
            r"\(\+254\)\s?\d{2}\s?\d{3}\s?\d{4}",
            r"\d{3}\s?\d{3}\s?\d{3}",
        ]
        for pattern in patterns:
            phones = re.findall(pattern, html)
            if phones:
                return phones[0].strip()
        return ""

    def _extract_social_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        links = []
        social_domains = ["linkedin.com", "facebook.com", "instagram.com", "twitter.com", "youtube.com"]
        for a in soup.find_all("a", href=True):
            href = a["href"]
            for domain in social_domains:
                if domain in href.lower() and href not in links:
                    links.append(href)
        return links

    def _extract_about_text(self, soup: BeautifulSoup) -> str:
        about_keywords = ["about us", "about", "who we are", "our company"]
        for keyword in about_keywords:
            for tag in soup.find_all(["section", "div", "article"]):
                heading = tag.find(["h1", "h2", "h3", "h4"])
                if heading and keyword in heading.text.lower():
                    paragraphs = tag.find_all("p")
                    return " ".join(p.text for p in paragraphs[:5])
        return ""

    def _extract_services(self, soup: BeautifulSoup) -> List[str]:
        services = []
        service_keywords = ["service", "solution", "what we do", "our work"]
        for keyword in service_keywords:
            for tag in soup.find_all(["section", "div", "article"]):
                heading = tag.find(["h1", "h2", "h3", "h4"])
                if heading and keyword in heading.text.lower():
                    items = tag.find_all(["li", "p", "span", "h3", "h4"])
                    for item in items:
                        text = item.text.strip()
                        if text and len(text) < 200:
                            services.append(text)
        return list(dict.fromkeys(services))[:20]

    def _find_employee_indicators(self, soup: BeautifulSoup) -> List[str]:
        indicators = []
        text = soup.get_text()
        patterns = [
            r"(\d+)\+?\s*employees",
            r"team of\s*(\d+)",
            r"staff of\s*(\d+)",
            r"(\d+)\s*people",
        ]
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                indicators.append(f"{m} employees")
        return indicators

    def _find_founding_info(self, soup: BeautifulSoup) -> List[str]:
        info = []
        text = soup.get_text()
        patterns = [
            r"(?:founded|established|incorporated|started)\s*(?:in|:)?\s*(\d{4})",
            r"since\s*(\d{4})",
        ]
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                year = int(m)
                if 1900 < year < 2030:
                    info.append(f"Founded {year}")
        return info

    def _find_growth_indicators(self, soup: BeautifulSoup) -> List[str]:
        indicators = []
        text = soup.get_text().lower()
        growth_terms = {
            "hiring": ["hiring", "career", "join our team", "vacancy", "job opening"],
            "new office": ["new office", "new branch", "opening soon"],
            "expansion": ["expansion", "expanding", "growing team"],
            "award": ["award", "winner", "recognized", "certified"],
            "partnership": ["partner", "partnership", "collaboration"],
        }
        for category, terms in growth_terms.items():
            for term in terms:
                if term in text:
                    indicators.append(category)
                    break
        return indicators

    def _find_procurement_indicators(self, soup: BeautifulSoup, html: str) -> List[str]:
        indicators = []
        combined = (soup.get_text() + " " + html).lower()
        procurement_terms = [
            "procurement", "tender", "rfq", "vendor registration", "supplier registration",
            "e-procurement", "ifmis", "tendersure", "tendersoko", "government contract",
            "public procurement", "bid document", "request for quotation",
        ]
        for term in procurement_terms:
            if term in combined:
                indicators.append(term)
        return indicators

    def _find_tech_indicators(self, soup: BeautifulSoup) -> List[str]:
        indicators = []
        text = soup.get_text().lower()
        tech_terms = [
            "software", "mobile app", "crm", "erp", "cloud", "digital transformation",
            "e-commerce", "online booking", "it department", "it system",
            "network", "server", "website", "online platform",
        ]
        for term in tech_terms:
            if term in text:
                indicators.append(term)
        return indicators

    def analyze_social_media(self, linkedin_url: Optional[str] = None,
                             facebook_url: Optional[str] = None) -> Dict[str, Any]:
        result = {
            "has_linkedin": bool(linkedin_url),
            "has_facebook": bool(facebook_url),
            "social_presence_score": 0,
        }
        score = 0
        if linkedin_url:
            score += 3
        if facebook_url:
            score += 2
        result["social_presence_score"] = score
        return result
