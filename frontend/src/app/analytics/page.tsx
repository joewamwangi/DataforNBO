"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { DashboardStats, CRMStats } from "@/types";
import {
  BarChart3,
  PieChart,
  TrendingUp,
  Users,
  Target,
} from "lucide-react";

export default function AnalyticsPage() {
  const [companyStats, setCompanyStats] = useState<DashboardStats | null>(null);
  const [crmStats, setCrmStats] = useState<CRMStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [cs, crm] = await Promise.all([
          api.getCompanyStats(),
          api.getCRMStats(),
        ]);
        setCompanyStats(cs);
        setCrmStats(crm);
      } catch (err) {
        console.error("Failed to load analytics:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-muted-foreground">Loading analytics...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Analytics</h1>
        <p className="text-muted-foreground">Lead pipeline and performance metrics</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <PieChart className="h-4 w-4 text-primary" />
              Lead Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">Hot Leads (70-100)</span>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-32 rounded-full bg-secondary overflow-hidden">
                    <div
                      className="h-full bg-green-500 rounded-full"
                      style={{
                        width: `${
                          ((companyStats?.hot_leads || 0) / (companyStats?.active_companies || 1)) * 100
                        }%`,
                      }}
                    />
                  </div>
                  <Badge variant="outline" className="text-green-500">
                    {companyStats?.hot_leads || 0}
                  </Badge>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Warm Leads (50-69)</span>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-32 rounded-full bg-secondary overflow-hidden">
                    <div
                      className="h-full bg-yellow-500 rounded-full"
                      style={{
                        width: `${
                          ((companyStats?.warm_leads || 0) / (companyStats?.active_companies || 1)) * 100
                        }%`,
                      }}
                    />
                  </div>
                  <Badge variant="outline" className="text-yellow-500">
                    {companyStats?.warm_leads || 0}
                  </Badge>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Other Active</span>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-32 rounded-full bg-secondary overflow-hidden">
                    <div
                      className="h-full bg-muted-foreground rounded-full"
                      style={{
                        width: `${
                          (((companyStats?.active_companies || 0) -
                            (companyStats?.hot_leads || 0) -
                            (companyStats?.warm_leads || 0)) /
                            (companyStats?.active_companies || 1)) * 100
                        }%`,
                      }}
                    />
                  </div>
                  <Badge variant="outline">
                    {(companyStats?.active_companies || 0) -
                      (companyStats?.hot_leads || 0) -
                      (companyStats?.warm_leads || 0)}
                  </Badge>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Excluded</span>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-32 rounded-full bg-secondary overflow-hidden">
                    <div
                      className="h-full bg-red-500/50 rounded-full"
                      style={{
                        width: `${
                          ((companyStats?.excluded_companies || 0) / ((companyStats?.total_companies || 0) || 1)) * 100
                        }%`,
                      }}
                    />
                  </div>
                  <Badge variant="outline" className="text-red-500">
                    {companyStats?.excluded_companies || 0}
                  </Badge>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-primary" />
              Sales Pipeline
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">New Leads</span>
                <Badge variant="outline" className="text-blue-500">{crmStats?.new || 0}</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Contacted</span>
                <Badge variant="outline" className="text-yellow-500">{crmStats?.contacted || 0}</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Proposals Sent</span>
                <Badge variant="outline" className="text-purple-500">{crmStats?.proposal_sent || 0}</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Won</span>
                <Badge variant="outline" className="text-green-500">{crmStats?.won || 0}</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Lost</span>
                <Badge variant="outline" className="text-red-500">{crmStats?.lost || 0}</Badge>
              </div>
              <div className="pt-2 border-t border-border">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Win Rate</span>
                  <span className="text-sm font-bold text-green-500">
                    {((crmStats?.won || 0) / Math.max((crmStats?.won || 0) + (crmStats?.lost || 0), 1)) * 100}%
                  </span>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4 text-primary" />
              Top Industries
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {(companyStats?.top_industries ?? []).map((ind) => {
                const maxCount = Math.max(...(companyStats?.top_industries ?? []).map((i) => i.count), 1);
                return (
                  <div key={ind.name}>
                    <div className="flex justify-between text-sm mb-1">
                      <span>{ind.name || "Unknown"}</span>
                      <span className="text-muted-foreground">{ind.count}</span>
                    </div>
                    <div className="h-2 rounded-full bg-secondary overflow-hidden">
                      <div
                        className="h-full bg-primary rounded-full"
                        style={{ width: `${(ind.count / maxCount) * 100}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Users className="h-4 w-4 text-primary" />
              Key Metrics
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center p-3 rounded-lg bg-secondary/50">
                <div className="text-2xl font-bold text-primary">
                  {companyStats?.average_score || 0}
                </div>
                <div className="text-xs text-muted-foreground">Avg Lead Score</div>
              </div>
              <div className="text-center p-3 rounded-lg bg-secondary/50">
                <div className="text-2xl font-bold text-yellow-500">
                  {companyStats?.hot_leads || 0 + companyStats?.warm_leads || 0}
                </div>
                <div className="text-xs text-muted-foreground">Qualified Leads</div>
              </div>
              <div className="text-center p-3 rounded-lg bg-secondary/50">
                <div className="text-2xl font-bold text-blue-500">
                  {companyStats?.active_companies || 0}
                </div>
                <div className="text-xs text-muted-foreground">Active Pipeline</div>
              </div>
              <div className="text-center p-3 rounded-lg bg-secondary/50">
                <div className="text-2xl font-bold text-green-500">
                  {crmStats?.follow_ups_today || 0}
                </div>
                <div className="text-xs text-muted-foreground">Follow-ups Today</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
