"use client";

import React from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowLeft, Clock, Database, Code2, Download } from "lucide-react";
import { useDashboardStore } from "@/stores/dashboardStore";
import ChartRenderer from "@/components/charts/ChartRenderer";
import InsightPanel from "@/components/insights/InsightPanel";
import SuggestionsCarousel from "@/components/insights/SuggestionsCarousel";
import { formatDuration } from "@/utils/formatting";
import type { ChartType } from "@/types";

export default function DashboardViewPage() {
  const router = useRouter();
  const { currentDashboard } = useDashboardStore();

  if (!currentDashboard) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="text-center">
          <Database size={48} className="mx-auto text-slate-300 mb-4" />
          <h2 className="text-xl font-bold mb-2">No active dashboard session.</h2>
          <button onClick={() => router.push("/dashboard")} className="text-blue-600 font-medium">Return to Dashboard</button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-6 bg-slate-50">
       <button
        onClick={() => router.back()}
        className="flex items-center gap-2 text-sm font-medium mb-8 transition-colors text-slate-600 hover:text-slate-900"
      >
        <ArrowLeft size={16} /> Back to Query
      </button>

      <div className="max-w-6xl mx-auto space-y-6">
          <div
            className="rounded-xl p-5 flex flex-wrap items-center justify-between gap-3 bg-white shadow-sm border border-slate-200"
          >
            <div>
              <p className="text-sm font-semibold text-slate-900">
                {currentDashboard.query_metadata.original_query}
              </p>
              <div className="flex items-center gap-4 mt-1.5 text-xs text-slate-500">
                <span className="flex items-center gap-1"><Clock size={12} /> {formatDuration(currentDashboard.generation_time_ms)}</span>
                <span className="flex items-center gap-1"><Database size={12} /> {currentDashboard.data_results.row_count} rows</span>
                <span className="px-2 py-0.5 rounded-full bg-blue-50 text-blue-700">
                  {currentDashboard.chart_config.type.replace(/_/g, " ")}
                </span>
              </div>
            </div>
            <div className="flex items-center gap-2">
               <button className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-100 text-slate-600">
                <Code2 size={13} /> View SQL
              </button>
              <button className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-100 text-slate-600">
                <Download size={13} /> Export CSV
              </button>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-6">
            <ChartRenderer
              type={currentDashboard.chart_config.type as ChartType}
              data={currentDashboard.chart_config.data}
              config={currentDashboard.chart_config.config}
              colors={currentDashboard.chart_config.colors}
            />
          </div>

          <InsightPanel insights={currentDashboard.insights} />

          <SuggestionsCarousel
            suggestions={currentDashboard.suggestions}
            onSelect={() => router.push("/dashboard")}
          />
      </div>
    </div>
  );
}
