"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { getScoreColor, getScoreLabel } from "@/lib/utils";
import { DashboardStats, Company } from "@/types";
import {
  Building2,
  Target,
  TrendingUp,
  AlertTriangle,
  Users,
  ArrowRight,
  BarChart3,
  MapPin,
} from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [topLeads, setTopLeads] = useState<Company[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [statsData, leadsData] = await Promise.all([
          api.getCompanyStats(),
          api.listCompanies({ sort_by: "lead_score", sort_order: "desc", page_size: 5 }),
        ]);
        setStats(statsData);
        setTopLeads(leadsData.items);
      } catch (err) {
        console.error("Failed to load dashboard:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-muted-foreground">Loading dashboard...</div>
      </div>
    );
  }

  const statCards = [
    {
      title: "Total Companies",
      value: stats?.total_companies ?? 0,
      icon: Building2,
      color: "text-blue-500",
    },
    {
      title: "Active Leads",
      value: stats?.active_companies ?? 0,
      icon: Users,
      color: "text-green-500",
    },
    {
      title: "Hot Leads",
      value: stats?.hot_leads ?? 0,
      icon: Target,
      color: "text-yellow-500",
    },
    {
      title: "Average Score",
      value: stats?.average_score ?? 0,
      icon: TrendingUp,
      color: "text-purple-500",
      suffix: "%",
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">Lead Intelligence Overview</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <Card key={card.title}>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  {card.title}
                </CardTitle>
                <Icon className={`h-4 w-4 ${card.color}`} />
              </CardHeader>
              <CardContent>
                <div className={`text-2xl font-bold ${card.color}`}>
                  {card.value}
                  {card.suffix}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Target className="h-4 w-4 text-primary" />
              Top Leads
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {topLeads.map((company) => (
                <Link
                  key={company.id}
                  href={`/leads/${company.id}`}
                  className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-accent"
                >
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium truncate">{company.company_name}</p>
                    <p className="text-xs text-muted-foreground">
                      {company.industry} &middot; {company.location || "Nairobi"}
                    </p>
                  </div>
                  <div className="ml-4 text-right">
                    <div className={`text-lg font-bold ${getScoreColor(company.lead_score)}`}>
                      {Math.round(company.lead_score)}
                    </div>
                    <Badge variant="outline" className="text-[10px]">
                      {getScoreLabel(company.lead_score)}
                    </Badge>
                  </div>
                </Link>
              ))}
              {topLeads.length === 0 && (
                <p className="text-sm text-muted-foreground text-center py-4">
                  No leads yet. Add your first company to get started.
                </p>
              )}
            </div>
            {topLeads.length > 0 && (
              <Button variant="link" size="sm" className="mt-3 w-full" asChild>
                <Link href="/leads">
                  View All Leads <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
            )}
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-primary" />
                Top Industries
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {(stats?.top_industries ?? []).slice(0, 5).map((ind) => (
                  <div key={ind.name} className="flex items-center justify-between">
                    <span className="text-sm truncate flex-1">{ind.name || "Unknown"}</span>
                    <Badge variant="secondary">{ind.count}</Badge>
                  </div>
                ))}
                {(stats?.top_industries ?? []).length === 0 && (
                  <p className="text-sm text-muted-foreground text-center py-4">No data yet</p>
                )}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-4 w-4 text-primary" />
                Top Locations
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {(stats?.top_locations ?? []).slice(0, 5).map((loc) => (
                  <div key={loc.name} className="flex items-center justify-between">
                    <span className="text-sm truncate flex-1">{loc.name || "Unknown"}</span>
                    <Badge variant="secondary">{loc.count}</Badge>
                  </div>
                ))}
                {(stats?.top_locations ?? []).length === 0 && (
                  <p className="text-sm text-muted-foreground text-center py-4">No data yet</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
