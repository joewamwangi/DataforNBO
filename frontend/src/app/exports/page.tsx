"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import {
  Download,
  FileSpreadsheet,
  FileJson,
  FileText,
  CheckCircle2,
  Loader2,
} from "lucide-react";

const exportFormats = [
  {
    key: "csv",
    label: "CSV",
    description: "Universal spreadsheet format, compatible with Excel and Google Sheets",
    icon: FileText,
    color: "text-green-500",
  },
  {
    key: "excel",
    label: "Excel (XLSX)",
    description: "Full Excel workbook with formatting",
    icon: FileSpreadsheet,
    color: "text-blue-500",
  },
  {
    key: "json",
    label: "JSON",
    description: "Machine-readable format for API integration",
    icon: FileJson,
    color: "text-yellow-500",
  },
];

export default function ExportsPage() {
  const [includeAnalysis, setIncludeAnalysis] = useState(false);
  const [exporting, setExporting] = useState<string | null>(null);

  const handleExport = async (format: string) => {
    setExporting(format);
    try {
      const url = api.getExportUrl(format as "csv" | "excel" | "json", includeAnalysis);
      window.open(url, "_blank");
    } catch (err) {
      console.error("Export failed:", err);
    } finally {
      setTimeout(() => setExporting(null), 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Exports</h1>
        <p className="text-muted-foreground">Download your lead data in various formats</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Export Options</CardTitle>
          <CardDescription>
            Choose a format and optional data to include
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={includeAnalysis}
                onChange={(e) => setIncludeAnalysis(e.target.checked)}
                className="rounded border-input"
              />
              <span className="text-sm">Include AI Analysis fields</span>
            </label>
            <Badge variant="secondary">Adds ICT/ELV insights, decision maker info, outreach strategy</Badge>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {exportFormats.map((fmt) => {
              const Icon = fmt.icon;
              const isLoading = exporting === fmt.key;

              return (
                <Card
                  key={fmt.key}
                  className="border-2 transition-colors hover:border-primary/50 cursor-pointer"
                  onClick={() => handleExport(fmt.key)}
                >
                  <CardContent className="p-6 text-center">
                    <Icon className={`h-10 w-10 mx-auto mb-3 ${fmt.color}`} />
                    <h3 className="font-semibold mb-1">{fmt.label}</h3>
                    <p className="text-xs text-muted-foreground mb-4">{fmt.description}</p>
                    <Button
                      variant={isLoading ? "default" : "outline"}
                      className="w-full"
                      disabled={isLoading}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleExport(fmt.key);
                      }}
                    >
                      {isLoading ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Exporting...
                        </>
                      ) : (
                        <>
                          <Download className="mr-2 h-4 w-4" />
                          Export {fmt.key.toUpperCase()}
                        </>
                      )}
                    </Button>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Quick Export Actions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Export All Active Leads (CSV)</p>
                <p className="text-xs text-muted-foreground">All non-excluded companies with lead scores</p>
              </div>
              <Button variant="outline" size="sm" onClick={() => handleExport("csv")}>
                <Download className="mr-2 h-4 w-4" />
                Download
              </Button>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Export Hot & Warm Leads (Excel)</p>
                <p className="text-xs text-muted-foreground">Leads with score 50+ including AI analysis</p>
              </div>
              <Button variant="outline" size="sm" onClick={() => handleExport("excel")}>
                <Download className="mr-2 h-4 w-4" />
                Download
              </Button>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Full Data Export (JSON)</p>
                <p className="text-xs text-muted-foreground">Complete dataset for API integration</p>
              </div>
              <Button variant="outline" size="sm" onClick={() => handleExport("json")}>
                <Download className="mr-2 h-4 w-4" />
                Download
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
