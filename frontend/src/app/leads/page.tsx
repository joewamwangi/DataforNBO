"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { getScoreColor, getScoreLabel, formatDate, formatNumber, getScoreBg } from "@/lib/utils";
import { Company, CompanyFilters } from "@/types";
import {
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  MoreHorizontal,
  RefreshCw,
  Plus,
  BarChart3,
} from "lucide-react";
import Link from "next/link";

const PAGE_SIZE = 20;

const industryOptions = [
  { value: "consulting", label: "Consulting" },
  { value: "marketing", label: "Marketing" },
  { value: "recruitment", label: "Recruitment" },
  { value: "accounting", label: "Accounting" },
  { value: "law", label: "Law Firms" },
  { value: "real estate", label: "Real Estate" },
  { value: "logistics", label: "Logistics" },
  { value: "hospitality", label: "Hospitality" },
  { value: "software", label: "Software" },
  { value: "technology", label: "Technology" },
  { value: "medical", label: "Medical" },
  { value: "education", label: "Education" },
];

const locationOptions = [
  { value: "westlands", label: "Westlands" },
  { value: "kilimani", label: "Kilimani" },
  { value: "lavington", label: "Lavington" },
  { value: "karen", label: "Karen" },
  { value: "langata", label: "Langata" },
  { value: "ngong", label: "Ngong" },
  { value: "ruiru", label: "Ruiru" },
  { value: "thika", label: "Thika" },
];

export default function LeadsPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [companies, setCompanies] = useState<Company[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState<CompanyFilters>({
    search: searchParams.get("search") || "",
    sort_by: "lead_score",
    sort_order: "desc",
    page_size: PAGE_SIZE,
  });

  const loadCompanies = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.listCompanies({ ...filters, page });
      setCompanies(data.items);
      setTotal(data.total);
      setTotalPages(data.total_pages);
    } catch (err) {
      console.error("Failed to load companies:", err);
    } finally {
      setLoading(false);
    }
  }, [filters, page]);

  useEffect(() => {
    loadCompanies();
  }, [loadCompanies]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Leads</h1>
          <p className="text-muted-foreground">{total} companies discovered</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={loadCompanies}>
            <RefreshCw className="mr-2 h-4 w-4" />
            Refresh
          </Button>
          <Button
            size="sm"
            onClick={() => {
              const url = prompt("Enter company website URL to discover:");
              if (url) {
                api.discoverCompany(url).then(() => {
                  loadCompanies();
                });
              }
            }}
          >
            <Plus className="mr-2 h-4 w-4" />
            Discover
          </Button>
        </div>
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-sm font-medium">
            <Filter className="h-4 w-4" />
            Filters
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-3">
            <div className="flex-1 min-w-[200px]">
              <Input
                placeholder="Search companies..."
                value={filters.search || ""}
                onChange={(e) => {
                  setFilters((f) => ({ ...f, search: e.target.value }));
                  setPage(1);
                }}
              />
            </div>
            <Select
              options={[{ value: "", label: "All Industries" }, ...industryOptions]}
              placeholder="All Industries"
              value={filters.industry || ""}
              onChange={(e) => {
                setFilters((f) => ({ ...f, industry: e.target.value || undefined }));
                setPage(1);
              }}
              className="w-[180px]"
            />
            <Select
              options={[{ value: "", label: "All Locations" }, ...locationOptions]}
              placeholder="All Locations"
              value={filters.location || ""}
              onChange={(e) => {
                setFilters((f) => ({ ...f, location: e.target.value || undefined }));
                setPage(1);
              }}
              className="w-[160px]"
            />
            <Select
              options={[
                { value: "desc", label: "Highest Score" },
                { value: "asc", label: "Lowest Score" },
              ]}
              value={filters.sort_order || "desc"}
              onChange={(e) => {
                setFilters((f) => ({ ...f, sort_order: e.target.value }));
              }}
              className="w-[150px]"
            />
          </div>
        </CardContent>
      </Card>

      <div className="space-y-2">
        {loading ? (
          <Card>
            <CardContent className="py-8 text-center text-muted-foreground">
              Loading leads...
            </CardContent>
          </Card>
        ) : companies.length === 0 ? (
          <Card>
            <CardContent className="py-8 text-center text-muted-foreground">
              No companies found. Try adjusting your filters or discover new companies.
            </CardContent>
          </Card>
        ) : (
          companies.map((company) => (
            <Link key={company.id} href={`/leads/${company.id}`}>
              <Card className="transition-colors hover:bg-accent/50 cursor-pointer">
                <CardContent className="p-4">
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="font-semibold truncate">{company.company_name}</h3>
                        {company.priority_area && (
                          <Badge variant="secondary" className="text-[10px]">
                            Priority Area
                          </Badge>
                        )}
                      </div>
                      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
                        {company.industry && <span>{company.industry}</span>}
                        {company.location && <span>{company.location}</span>}
                        {company.employee_estimate && (
                          <span>{formatNumber(company.employee_estimate)} employees</span>
                        )}
                        {company.year_founded && <span>Founded {company.year_founded}</span>}
                        {company.website && (
                          <a
                            href={company.website}
                            target="_blank"
                            rel="noopener noreferrer"
                            onClick={(e) => e.stopPropagation()}
                            className="flex items-center gap-1 text-primary hover:underline"
                          >
                            <ExternalLink className="h-3 w-3" />
                            Website
                          </a>
                        )}
                      </div>
                      {company.score_rationale && (
                        <p className="text-xs text-muted-foreground mt-2 line-clamp-1">
                          {company.score_rationale}
                        </p>
                      )}
                    </div>
                    <div className="flex flex-col items-center gap-1">
                      <div
                        className={`text-2xl font-bold ${getScoreColor(company.lead_score)}`}
                      >
                        {Math.round(company.lead_score)}
                      </div>
                      <Badge
                        variant="outline"
                        className={`text-[10px] ${getScoreColor(company.lead_score)}`}
                      >
                        {getScoreLabel(company.lead_score)}
                      </Badge>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))
        )}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            Page {page} of {totalPages} ({total} total)
          </p>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft className="h-4 w-4" />
              Previous
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= totalPages}
              onClick={() => setPage((p) => p + 1)}
            >
              Next
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
