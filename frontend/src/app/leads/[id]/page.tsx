"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { getScoreColor, getScoreLabel, formatDate, formatNumber } from "@/lib/utils";
import { Company, Analysis, CRMRecord } from "@/types";
import {
  ArrowLeft,
  ExternalLink,
  Globe,
  Mail,
  Phone,
  MapPin,
  Linkedin,
  Facebook,
  Instagram,
  Building2,
  Calendar,
  Users,
  Target,
  Shield,
  Lightbulb,
  AlertTriangle,
  CheckCircle,
  Zap,
  RefreshCw,
  BarChart3,
  MessageSquare,
} from "lucide-react";
import Link from "next/link";

export default function LeadDetailPage() {
  const params = useParams();
  const id = Number(params.id);
  const [company, setCompany] = useState<Company | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [crm, setCrm] = useState<CRMRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const companyData = await api.getCompany(id);
        setCompany(companyData);

        const [analysisData, crmData] = await Promise.allSettled([
          api.getAnalysis(id),
          api.listCRM({ company_id: id }),
        ]);

        if (analysisData.status === "fulfilled") setAnalysis(analysisData.value);
        if (crmData.status === "fulfilled" && crmData.value.items.length > 0) {
          setCrm(crmData.value.items[0]);
        }
      } catch (err) {
        console.error("Failed to load lead:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      const result = await api.analyzeCompany(id, true);
      setAnalysis(result);
    } catch (err) {
      console.error("Analysis failed:", err);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleStatusChange = async (status: string) => {
    try {
      if (crm) {
        const updated = await api.updateCRMRecord(crm.id, { status });
        setCrm(updated);
      } else {
        const created = await api.createCRMRecord({
          company_id: id,
          status,
        });
        setCrm(created);
      }
    } catch (err) {
      console.error("CRM update failed:", err);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-muted-foreground">Loading lead details...</div>
      </div>
    );
  }

  if (!company) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-muted-foreground">Company not found</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link href="/leads">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold">{company.company_name}</h1>
            <div className={`text-3xl font-bold ${getScoreColor(company.lead_score)}`}>
              {Math.round(company.lead_score)}
            </div>
            <Badge variant="outline" className={getScoreColor(company.lead_score)}>
              {getScoreLabel(company.lead_score)}
            </Badge>
          </div>
          <p className="text-muted-foreground">
            {company.industry} &middot; {company.location || "Nairobi"}
          </p>
        </div>
      </div>

      {company.is_excluded && (
        <Card className="border-destructive/50 bg-destructive/5">
          <CardContent className="py-3">
            <div className="flex items-center gap-2 text-destructive">
              <AlertTriangle className="h-4 w-4" />
              <span className="text-sm font-medium">Excluded: {company.exclusion_reason}</span>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Building2 className="h-4 w-4 text-primary" />
                Company Details
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4 text-sm">
                {company.website && (
                  <div className="flex items-center gap-2">
                    <Globe className="h-4 w-4 text-muted-foreground" />
                    <a href={company.website} target="_blank" rel="noopener noreferrer" className="text-primary hover:underline truncate">
                      {company.website}
                    </a>
                  </div>
                )}
                {company.public_email && (
                  <div className="flex items-center gap-2">
                    <Mail className="h-4 w-4 text-muted-foreground" />
                    <span className="truncate">{company.public_email}</span>
                  </div>
                )}
                {company.public_phone && (
                  <div className="flex items-center gap-2">
                    <Phone className="h-4 w-4 text-muted-foreground" />
                    <span>{company.public_phone}</span>
                  </div>
                )}
                {company.location && (
                  <div className="flex items-center gap-2">
                    <MapPin className="h-4 w-4 text-muted-foreground" />
                    <span>{company.location}{company.county ? `, ${company.county}` : ""}</span>
                  </div>
                )}
                {company.employee_estimate && (
                  <div className="flex items-center gap-2">
                    <Users className="h-4 w-4 text-muted-foreground" />
                    <span>{formatNumber(company.employee_estimate)} employees</span>
                  </div>
                )}
                {company.year_founded && (
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-muted-foreground" />
                    <span>Founded {company.year_founded}</span>
                  </div>
                )}
              </div>

              {company.description && (
                <p className="text-sm text-muted-foreground mt-4">{company.description}</p>
              )}

              <div className="flex flex-wrap gap-2 mt-4">
                {company.linkedin_url && (
                  <a href={company.linkedin_url} target="_blank" rel="noopener noreferrer">
                    <Badge variant="secondary" className="cursor-pointer hover:bg-accent">
                      <Linkedin className="h-3 w-3 mr-1" /> LinkedIn
                    </Badge>
                  </a>
                )}
                {company.facebook_url && (
                  <a href={company.facebook_url} target="_blank" rel="noopener noreferrer">
                    <Badge variant="secondary" className="cursor-pointer hover:bg-accent">
                      <Facebook className="h-3 w-3 mr-1" /> Facebook
                    </Badge>
                  </a>
                )}
                {company.instagram_url && (
                  <a href={company.instagram_url} target="_blank" rel="noopener noreferrer">
                    <Badge variant="secondary" className="cursor-pointer hover:bg-accent">
                      <Instagram className="h-3 w-3 mr-1" /> Instagram
                    </Badge>
                  </a>
                )}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="h-4 w-4 text-primary" />
                AI Analysis
                <Button
                  variant="outline"
                  size="sm"
                  className="ml-auto"
                  onClick={handleAnalyze}
                  disabled={analyzing}
                >
                  <RefreshCw className={`mr-2 h-3 w-3 ${analyzing ? "animate-spin" : ""}`} />
                  {analyzing ? "Analyzing..." : analysis ? "Re-analyze" : "Analyze"}
                </Button>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {!analysis ? (
                <div className="text-center py-8 text-muted-foreground">
                  <Zap className="h-8 w-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">Click "Analyze" to generate AI-powered insights</p>
                </div>
              ) : (
                <div className="space-y-4">
                  <div className="grid gap-4 md:grid-cols-2">
                    <div>
                      <h4 className="text-sm font-medium flex items-center gap-2 mb-1">
                        <Lightbulb className="h-3 w-3 text-yellow-500" />
                        ICT Services Need
                      </h4>
                      <p className="text-sm text-muted-foreground">{analysis.ict_services_need}</p>
                    </div>
                    <div>
                      <h4 className="text-sm font-medium flex items-center gap-2 mb-1">
                        <Shield className="h-3 w-3 text-blue-500" />
                        ELV Services Need
                      </h4>
                      <p className="text-sm text-muted-foreground">{analysis.elv_services_need}</p>
                    </div>
                  </div>

                  <div className="grid gap-4 md:grid-cols-3">
                    <div>
                      <h4 className="text-xs font-medium text-muted-foreground mb-1">Decision Maker</h4>
                      <p className="text-sm">{analysis.decision_maker_type}</p>
                      <p className="text-xs text-muted-foreground">{analysis.decision_maker_estimated_role}</p>
                    </div>
                    <div>
                      <h4 className="text-xs font-medium text-muted-foreground mb-1">Budget Range</h4>
                      <p className="text-sm">{analysis.estimated_budget_range}</p>
                    </div>
                    <div>
                      <h4 className="text-xs font-medium text-muted-foreground mb-1">Sales Cycle</h4>
                      <p className="text-sm">{analysis.sales_cycle_estimate}</p>
                    </div>
                  </div>

                  <div>
                    <h4 className="text-sm font-medium flex items-center gap-2 mb-1">
                      <MessageSquare className="h-3 w-3 text-green-500" />
                      Outreach Strategy
                    </h4>
                    <p className="text-sm text-muted-foreground">{analysis.outreach_strategy}</p>
                  </div>

                  <div>
                    <h4 className="text-sm font-medium mb-1">Project Opportunities</h4>
                    <p className="text-sm text-muted-foreground">{analysis.project_opportunities}</p>
                  </div>

                  {analysis.recommended_services.length > 0 && (
                    <div>
                      <h4 className="text-sm font-medium mb-2">Recommended Services</h4>
                      <div className="flex flex-wrap gap-1">
                        {analysis.recommended_services.map((s) => (
                          <Badge key={s} variant="secondary">{s}</Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="grid gap-4 md:grid-cols-2">
                    <div>
                      <h4 className="text-sm font-medium flex items-center gap-2 mb-1">
                        <CheckCircle className="h-3 w-3 text-green-500" />
                        Strengths
                      </h4>
                      <ul className="text-sm text-muted-foreground space-y-1">
                        {analysis.strengths.map((s, i) => (
                          <li key={i} className="flex items-start gap-1">
                            <span className="text-green-500 mt-0.5">+</span> {s}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-sm font-medium flex items-center gap-2 mb-1">
                        <AlertTriangle className="h-3 w-3 text-red-500" />
                        Risk Factors
                      </h4>
                      <ul className="text-sm text-muted-foreground space-y-1">
                        {analysis.risk_factors.map((r, i) => (
                          <li key={i} className="flex items-start gap-1">
                            <span className="text-red-500 mt-0.5">!</span> {r}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {analysis.confidence_score && (
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <BarChart3 className="h-3 w-3" />
                      AI Confidence: {Math.round(analysis.confidence_score * 100)}%
                    </div>
                  )}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="h-4 w-4 text-primary" />
                Score Breakdown
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(company.score_breakdown || {}).map(([key, value]) => (
                  <div key={key}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-muted-foreground capitalize">
                        {key.replace(/_/g, " ")}
                      </span>
                      <span className={value >= 0 ? "text-green-500" : "text-red-500"}>
                        {value >= 0 ? "+" : ""}{Math.round(value)}
                      </span>
                    </div>
                    <div className="h-1.5 rounded-full bg-secondary overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all ${
                          value >= 0 ? "bg-green-500" : "bg-red-500"
                        }`}
                        style={{
                          width: `${Math.min(Math.abs(value) / 30 * 100, 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              {company.score_rationale && (
                <p className="text-xs text-muted-foreground mt-4">{company.score_rationale}</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageSquare className="h-4 w-4 text-primary" />
                CRM Status
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex flex-wrap gap-2">
                  {["new", "contacted", "proposal_sent", "won", "lost"].map((status) => (
                    <Button
                      key={status}
                      variant={crm?.status === status ? "default" : "outline"}
                      size="sm"
                      onClick={() => handleStatusChange(status)}
                      className="capitalize"
                    >
                      {status.replace(/_/g, " ")}
                    </Button>
                  ))}
                </div>
                {crm && (
                  <div className="text-xs text-muted-foreground space-y-1 mt-3">
                    {crm.contacted && <p>Contacted: {formatDate(crm.contacted)}</p>}
                    {crm.follow_up_date && <p>Follow-up: {formatDate(crm.follow_up_date)}</p>}
                    {crm.estimated_value && (
                      <p>Est. Value: KES {formatNumber(crm.estimated_value)}</p>
                    )}
                    <p>Outreaches: {crm.outreach_count}</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {company.growth_signals.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-green-500" />
                  Growth Signals
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-1">
                  {company.growth_signals.map((s, i) => (
                    <Badge key={i} variant="outline" className="text-green-500 border-green-500/30">
                      {s}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {company.procurement_signals.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-red-500" />
                  Procurement Signals
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-1">
                  {company.procurement_signals.map((s, i) => (
                    <Badge key={i} variant="outline" className="text-red-500 border-red-500/30">
                      {s}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

function TrendingUp(props: React.SVGProps<SVGSVGElement>) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <polyline points="22 7 13.5 15.5 8.5 10.5 2 17" />
      <polyline points="16 7 22 7 22 13" />
    </svg>
  );
}
