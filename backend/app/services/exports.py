import csv
import json
import io
from typing import List, Dict, Any
import pandas as pd


class ExportService:
    @staticmethod
    def export_csv(companies: List[Dict[str, Any]], include_analysis: bool = False) -> str:
        output = io.StringIO()
        fieldnames = [
            "Company Name", "Website", "Email", "Phone", "Industry",
            "Location", "County", "LinkedIn", "Facebook", "Instagram",
            "Employees", "Year Founded", "Description", "Lead Score",
            "Score Rating", "Growth Signals", "Technology Signals",
            "Procurement Signals", "Status",
        ]
        if include_analysis:
            fieldnames.extend([
                "ICT Services Need", "ELV Services Need",
                "Decision Maker", "Outreach Strategy", "Project Opportunities",
            ])

        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()

        for company in companies:
          row = {
                "Company Name": company.get("company_name", ""),
                "Website": company.get("website", ""),
                "Email": company.get("public_email", ""),
                "Phone": company.get("public_phone", ""),
                "Industry": company.get("industry", ""),
                "Location": company.get("location", ""),
                "County": company.get("county", ""),
                "LinkedIn": company.get("linkedin_url", ""),
                "Facebook": company.get("facebook_url", ""),
                "Instagram": company.get("instagram_url", ""),
                "Employees": company.get("employee_estimate", ""),
                "Year Founded": company.get("year_founded", ""),
                "Description": company.get("description", ""),
                "Lead Score": company.get("lead_score", 0),
                "Score Rating": ExportService._rating(company.get("lead_score", 0)),
                "Growth Signals": ", ".join(company.get("growth_signals", [])),
                "Technology Signals": ", ".join(company.get("technology_signals", [])),
                "Procurement Signals": ", ".join(company.get("procurement_signals", [])),
                "Status": "Excluded" if company.get("is_excluded") else "Active",
            }
            if include_analysis:
                analysis = company.get("analysis", {}) or {}
                row["ICT Services Need"] = analysis.get("ict_services_need", "")
                row["ELV Services Need"] = analysis.get("elv_services_need", "")
                row["Decision Maker"] = analysis.get("decision_maker_type", "")
                row["Outreach Strategy"] = analysis.get("outreach_strategy", "")
                row["Project Opportunities"] = analysis.get("project_opportunities", "")

            writer.writerow(row)

        return output.getvalue()

    @staticmethod
    def export_excel(companies: List[Dict[str, Any]], include_analysis: bool = False) -> bytes:
        rows = []
        for company in companies:
            row = {
                "Company Name": company.get("company_name"),
                "Website": company.get("website"),
                "Email": company.get("public_email"),
                "Phone": company.get("public_phone"),
                "Industry": company.get("industry"),
                "Location": company.get("location"),
                "County": company.get("county"),
                "LinkedIn": company.get("linkedin_url"),
                "Facebook": company.get("facebook_url"),
                "Instagram": company.get("instagram_url"),
                "Employees": company.get("employee_estimate"),
                "Year Founded": company.get("year_founded"),
                "Description": company.get("description"),
                "Lead Score": company.get("lead_score", 0),
                "Score Rating": ExportService._rating(company.get("lead_score", 0)),
                "Growth Signals": ", ".join(company.get("growth_signals", [])),
                "Technology Signals": ", ".join(company.get("technology_signals", [])),
                "Procurement Signals": ", ".join(company.get("procurement_signals", [])),
                "Status": "Excluded" if company.get("is_excluded") else "Active",
            }
            if include_analysis:
                analysis = company.get("analysis", {}) or {}
                row["ICT Services Need"] = analysis.get("ict_services_need", "")
                row["ELV Services Need"] = analysis.get("elv_services_need", "")
                row["Decision Maker"] = analysis.get("decision_maker_type", "")
                row["Outreach Strategy"] = analysis.get("outreach_strategy", "")
                row["Project Opportunities"] = analysis.get("project_opportunities", "")
            rows.append(row)

        df = pd.DataFrame(rows)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Leads")
        return output.getvalue()

    @staticmethod
    def export_json(companies: List[Dict[str, Any]]) -> str:
        return json.dumps(companies, indent=2, default=str)

    @staticmethod
    def _rating(score: float) -> str:
        if score >= 70:
            return "Hot"
        elif score >= 50:
            return "Warm"
        elif score >= 30:
            return "Lukewarm"
        else:
            return "Cold"
