"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Settings2, Database, Key, Cloud, Github } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Platform configuration</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-4 w-4 text-primary" />
              Data Sources
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Company Website Scraping</p>
                <p className="text-xs text-muted-foreground">Automated discovery from URLs</p>
              </div>
              <Badge variant="outline" className="text-green-500">Active</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Google Business Profile</p>
                <p className="text-xs text-muted-foreground">Public business information</p>
              </div>
              <Badge variant="outline" className="text-yellow-500">Limited</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">LinkedIn Company Pages</p>
                <p className="text-xs text-muted-foreground">Public company data only</p>
              </div>
              <Badge variant="outline" className="text-yellow-500">Manual</Badge>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Key className="h-4 w-4 text-primary" />
              API Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">NVIDIA NIM API</p>
                <p className="text-xs text-muted-foreground">AI analysis and insights</p>
              </div>
              <Badge variant={process.env.NEXT_PUBLIC_NVIDIA_API_KEY ? "default" : "outline"}>
                {process.env.NEXT_PUBLIC_NVIDIA_API_KEY ? "Configured" : "Not Set"}
              </Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Backend API</p>
                <p className="text-xs text-muted-foreground">FastAPI server connection</p>
              </div>
              <Badge variant="outline">
                {process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}
              </Badge>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Cloud className="h-4 w-4 text-primary" />
              Deployment
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Frontend (Vercel)</p>
                <p className="text-xs text-muted-foreground">Next.js on Vercel free tier</p>
              </div>
              <Badge variant="outline" className="text-green-500">Ready</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Backend (Railway)</p>
                <p className="text-xs text-muted-foreground">FastAPI on Railway free tier</p>
              </div>
              <Badge variant="outline" className="text-green-500">Ready</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Database (Railway PostgreSQL)</p>
                <p className="text-xs text-muted-foreground">PostgreSQL managed database</p>
              </div>
              <Badge variant="outline" className="text-green-500">Ready</Badge>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Github className="h-4 w-4 text-primary" />
              Scoring Engine
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Lead Scoring Model</p>
                <p className="text-xs text-muted-foreground">Weighted multi-factor scoring (0-100)</p>
              </div>
              <Badge variant="default">Active</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">Exclusion Rules</p>
                <p className="text-xs text-muted-foreground">Government, procurement, public sector filters</p>
              </div>
              <Badge variant="default">Active</Badge>
            </div>
            <div className="flex items-center justify-between rounded-lg border p-3">
              <div>
                <p className="text-sm font-medium">AI Analysis</p>
                <p className="text-xs text-muted-foreground">NVIDIA NIM Llama 3 70B (fallback: rules)</p>
              </div>
              <Badge variant="outline">Fallback Active</Badge>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
