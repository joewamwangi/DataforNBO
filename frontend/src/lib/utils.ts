import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function getScoreColor(score: number): string {
  if (score >= 70) return "text-green-500";
  if (score >= 50) return "text-yellow-500";
  if (score >= 30) return "text-orange-500";
  return "text-red-500";
}

export function getScoreBg(score: number): string {
  if (score >= 70) return "bg-green-500/10 border-green-500/30";
  if (score >= 50) return "bg-yellow-500/10 border-yellow-500/30";
  if (score >= 30) return "bg-orange-500/10 border-orange-500/30";
  return "bg-red-500/10 border-red-500/30";
}

export function getScoreLabel(score: number): string {
  if (score >= 70) return "Hot Lead";
  if (score >= 50) return "Warm Lead";
  if (score >= 30) return "Lukewarm";
  return "Cold Lead";
}

export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    new: "bg-blue-500/10 text-blue-500 border-blue-500/30",
    contacted: "bg-yellow-500/10 text-yellow-500 border-yellow-500/30",
    proposal_sent: "bg-purple-500/10 text-purple-500 border-purple-500/30",
    won: "bg-green-500/10 text-green-500 border-green-500/30",
    lost: "bg-red-500/10 text-red-500 border-red-500/30",
  };
  return colors[status] || "bg-gray-500/10 text-gray-500 border-gray-500/30";
}

export function formatDate(dateStr?: string): string {
  if (!dateStr) return "-";
  return new Date(dateStr).toLocaleDateString("en-KE", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatNumber(num?: number): string {
  if (num === undefined || num === null) return "-";
  return num.toLocaleString("en-KE");
}
