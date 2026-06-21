"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { api } from "@/lib/api";
import { getStatusColor, formatDate, formatNumber } from "@/lib/utils";
import { CRMRecord, CRMStats, Company } from "@/types";
import {
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  Phone,
  Mail,
  CheckCircle2,
  XCircle,
  Clock,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";

const statusOptions = [
  { value: "", label: "All Statuses" },
  { value: "new", label: "New" },
  { value: "contacted", label: "Contacted" },
  { value: "proposal_sent", label: "Proposal Sent" },
  { value: "won", label: "Won" },
  { value: "lost", label: "Lost" },
];

export default function CRMPage() {
  const [records, setRecords] = useState<CRMRecord[]>([]);
  const [stats, setStats] = useState<CRMStats | null>(null);
  const [companies, setCompanies] = useState<Record<number, Company>>({});
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [statusFilter, setStatusFilter] = useState("");

  const loadData = async () => {
    setLoading(true);
    try {
      const [crmData, statsData] = await Promise.all([
        api.listCRM({ page, page_size: 20, status: statusFilter || undefined }),
        api.getCRMStats(),
      ]);
      setRecords(crmData.items);
      setTotal(crmData.total);
      setStats(statsData);

      const companyIds = crmData.items.map((r) => r.company_id).filter(Boolean);
      const companyMap: Record<number, Company> = {};
      await Promise.all(
        companyIds.map(async (id) => {
          try {
            const c = await api.getCompany(id);
            companyMap[id] = c;
          } catch {}
        })
      );
      setCompanies(companyMap);
    } catch (err) {
      console.error("Failed to load CRM:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [page, statusFilter]);

  const statCards = [
    { label: "New", value: stats?.new || 0, color: "text-blue-500", icon: Clock },
    { label: "Contacted", value: stats?.contacted || 0, color: "text-yellow-500", icon: Phone },
    { label: "Proposals", value: stats?.proposal_sent || 0, color: "text-purple-500", icon: Mail },
    { label: "Won", value: stats?.won || 0, color: "text-green-500", icon: CheckCircle2 },
    { label: "Lost", value: stats?.lost || 0, color: "text-red-500", icon: XCircle },
    { label: "Today", value: stats?.follow_ups_today || 0, color: "text-orange-500", icon: TrendingUp },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">CRM</h1>
          <p className="text-muted-foreground">Track outreach and manage relationships</p>
        </div>
        <Button variant="outline" size="sm" onClick={loadData}>
          <RefreshCw className="mr-2 h-4 w-4" />
          Refresh
        </Button>
      </div>

      <div className="grid grid-cols-3 md:grid-cols-6 gap-3">
        {statCards.map((s) => {
          const Icon = s.icon;
          return (
            <Card key={s.label}>
              <CardContent className="p-3 text-center">
                <Icon className={`h-4 w-4 mx-auto mb-1 ${s.color}`} />
                <div className={`text-lg font-bold ${s.color}`}>{s.value}</div>
                <div className="text-[10px] text-muted-foreground">{s.label}</div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="flex gap-3">
        <Select
          options={statusOptions}
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            setPage(1);
          }}
          className="w-[180px]"
        />
      </div>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="py-8 text-center text-muted-foreground">Loading CRM records...</div>
          ) : records.length === 0 ? (
            <div className="py-8 text-center text-muted-foreground">
              No CRM records yet. Visit a lead to add CRM tracking.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left p-3 font-medium text-muted-foreground">Company</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Status</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Follow-up</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Contacted</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Value</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Outreach</th>
                    <th className="text-left p-3 font-medium text-muted-foreground">Next Action</th>
                  </tr>
                </thead>
                <tbody>
                  {records.map((record) => {
                    const company = companies[record.company_id];
                    return (
                      <tr key={record.id} className="border-b border-border hover:bg-accent/50">
                        <td className="p-3">
                          <Link
                            href={`/leads/${record.company_id}`}
                            className="font-medium hover:text-primary"
                          >
                            {company?.company_name || `Company #${record.company_id}`}
                          </Link>
                        </td>
                        <td className="p-3">
                          <Badge
                            variant="outline"
                            className={`text-[10px] ${getStatusColor(record.status)}`}
                          >
                            {record.status.replace(/_/g, " ")}
                          </Badge>
                        </td>
                        <td className="p-3 text-muted-foreground">
                          {formatDate(record.follow_up_date)}
                        </td>
                        <td className="p-3 text-muted-foreground">
                          {formatDate(record.contacted)}
                        </td>
                        <td className="p-3">
                          {record.estimated_value
                            ? `KES ${formatNumber(record.estimated_value)}`
                            : "-"}
                        </td>
                        <td className="p-3 text-muted-foreground">{record.outreach_count}</td>
                        <td className="p-3 text-muted-foreground max-w-[200px] truncate">
                          {record.next_action || "-"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {total > 20 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            Page {page} of {Math.ceil(total / 20)}
          </p>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
            >
              <ChevronLeft className="h-4 w-4" /> Previous
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= Math.ceil(total / 20)}
              onClick={() => setPage((p) => p + 1)}
            >
              Next <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
