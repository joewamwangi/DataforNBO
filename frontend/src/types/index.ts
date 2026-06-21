export interface Company {
  id: number;
  company_name: string;
  website?: string;
  public_email?: string;
  public_phone?: string;
  industry?: string;
  sub_industry?: string;
  location?: string;
  county?: string;
  priority_area: boolean;
  linkedin_url?: string;
  facebook_url?: string;
  instagram_url?: string;
  employee_estimate?: number;
  employee_range_min?: number;
  employee_range_max?: number;
  year_founded?: number;
  description?: string;
  growth_signals: string[];
  procurement_signals: string[];
  technology_signals: string[];
  lead_score: number;
  score_rationale?: string;
  score_breakdown: Record<string, number>;
  is_excluded: boolean;
  exclusion_reason?: string;
  data_source?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CompanyList {
  items: Company[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface CRMRecord {
  id: number;
  company_id: number;
  status: string;
  contacted?: string;
  follow_up_date?: string;
  proposal_sent?: string;
  won?: string;
  lost?: string;
  lost_reason?: string;
  assigned_to?: string;
  notes?: string;
  tags: string[];
  custom_fields: Record<string, unknown>;
  outreach_count: number;
  last_outreach?: string;
  next_action?: string;
  estimated_value?: number;
  probability?: number;
  created_at: string;
  updated_at: string;
}

export interface CRMStats {
  total_records: number;
  new: number;
  contacted: number;
  proposal_sent: number;
  won: number;
  lost: number;
  follow_ups_today: number;
}

export interface Analysis {
  id: number;
  company_id: number;
  ict_services_need?: string;
  elv_services_need?: string;
  decision_maker_type?: string;
  decision_maker_estimated_role?: string;
  outreach_strategy?: string;
  project_opportunities?: string;
  estimated_budget_range?: string;
  sales_cycle_estimate?: string;
  risk_factors: string[];
  strengths: string[];
  recommended_services: string[];
  confidence_score?: number;
  created_at: string;
}

export interface DashboardStats {
  total_companies: number;
  active_companies: number;
  excluded_companies: number;
  average_score: number;
  hot_leads: number;
  warm_leads: number;
  top_industries: { name: string; count: number }[];
  top_locations: { name: string; count: number }[];
}

export interface CompanyFilters {
  search?: string;
  industry?: string;
  location?: string;
  county?: string;
  min_score?: number;
  max_score?: number;
  min_employees?: number;
  max_employees?: number;
  year_from?: number;
  year_to?: number;
  priority_area?: boolean;
  is_excluded?: boolean;
  is_active?: boolean;
  sort_by?: string;
  sort_order?: string;
  page?: number;
  page_size?: number;
}
