import { Company, CompanyList, CompanyFilters, CRMRecord, CRMStats, Analysis, DashboardStats } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API ${res.status}: ${error}`);
  }
  return res.json();
}

export const api = {
  // Companies
  async listCompanies(filters: CompanyFilters = {}): Promise<CompanyList> {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") {
        params.set(key, String(value));
      }
    });
    return fetchApi(`/api/companies?${params.toString()}`);
  },

  async getCompany(id: number): Promise<Company> {
    return fetchApi(`/api/companies/${id}`);
  },

  async createCompany(data: Partial<Company>): Promise<Company> {
    return fetchApi("/api/companies", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  async updateCompany(id: number, data: Partial<Company>): Promise<Company> {
    return fetchApi(`/api/companies/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  async deleteCompany(id: number): Promise<void> {
    return fetchApi(`/api/companies/${id}`, { method: "DELETE" });
  },

  async discoverCompany(url: string): Promise<Company> {
    return fetchApi(`/api/companies/discover?url=${encodeURIComponent(url)}`, {
      method: "POST",
    });
  },

  async getCompanyStats(): Promise<DashboardStats> {
    return fetchApi("/api/companies/stats");
  },

  // CRM
  async listCRM(params?: {
    page?: number;
    page_size?: number;
    status?: string;
    company_id?: number;
  }): Promise<{ items: CRMRecord[]; total: number; page: number; page_size: number }> {
    const searchParams = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined) searchParams.set(key, String(value));
      });
    }
    return fetchApi(`/api/crm?${searchParams.toString()}`);
  },

  async getCRMStats(): Promise<CRMStats> {
    return fetchApi("/api/crm/stats");
  },

  async createCRMRecord(data: Partial<CRMRecord>): Promise<CRMRecord> {
    return fetchApi("/api/crm", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  async updateCRMRecord(id: number, data: Partial<CRMRecord>): Promise<CRMRecord> {
    return fetchApi(`/api/crm/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  },

  // Analysis
  async analyzeCompany(company_id: number, force_refresh = false): Promise<Analysis> {
    return fetchApi("/api/analysis/analyze", {
      method: "POST",
      body: JSON.stringify({ company_id, force_refresh }),
    });
  },

  async getAnalysis(company_id: number): Promise<Analysis> {
    return fetchApi(`/api/analysis/${company_id}`);
  },

  // Exports
  getExportUrl(format: "csv" | "excel" | "json", include_analysis = false, company_ids?: string): string {
    const params = new URLSearchParams();
    if (include_analysis) params.set("include_analysis", "true");
    if (company_ids) params.set("company_ids", company_ids);
    return `${API_BASE}/api/exports/${format}?${params.toString()}`;
  },
};
