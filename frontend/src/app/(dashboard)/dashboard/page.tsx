"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Sparkles, Clock, Database, Download, Code2, Share2, HelpCircle, X } from "lucide-react";
import { useSearchParams, useRouter } from "next/navigation";
import { sendQuery, getSuggestions, exportData } from "@/utils/api";
import { useDashboardStore } from "@/stores/dashboardStore";
import type { QueryResponse, ChartType } from "@/types";
import ChartRenderer from "@/components/charts/ChartRenderer";
import InsightPanel from "@/components/insights/InsightPanel";
import SuggestionsCarousel from "@/components/insights/SuggestionsCarousel";
import UploadZone from "@/components/upload/UploadZone";
import { formatDuration } from "@/utils/formatting";

export default function DashboardPage() {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [showSQL, setShowSQL] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const [showGuide, setShowGuide] = useState(false);
  const { currentDashboard, isLoading, error, setCurrentDashboard, addDashboard, setLoading, setError } = useDashboardStore();

  const searchParams = useSearchParams();
  const router = useRouter();

  useEffect(() => {
    const sharedQuery = searchParams.get("query");
    if (sharedQuery && !currentDashboard && !isLoading) {
      setQuery(sharedQuery);
      handleSubmit(sharedQuery);
    }
    getSuggestions()
      .then((res) => setSuggestions(res.suggestions))
      .catch(() => {});
  }, [searchParams]);

  const handleShare = () => {
    if (!currentDashboard) return;
    const url = new URL(window.location.href);
    url.searchParams.set("query", currentDashboard.query_metadata.original_query);
    url.searchParams.set("table", currentDashboard.chart_config.data.length > 0 ? "current" : "none");
    navigator.clipboard.writeText(url.toString());
    alert("Dashboard link copied to clipboard! Share it with your team.");
  };

  const handleSubmit = async (q?: string) => {
    const finalQuery = q || query;
    if (!finalQuery.trim() || isLoading) return;
    setLoading(true);
    setError(null);
    try {
      const result = await sendQuery(finalQuery);
      if (result.status === "error") {
        let msg = (result as any).message || "Query failed";
        if (msg.includes("ERROR_QUOTA") || msg.includes("429")) {
          msg = "AI Rate Limit Reached. The system is under heavy load or quota is exhausted. Please wait a moment and try again.";
        }
        setError(msg);
      } else {
        addDashboard(result as QueryResponse);
      }
    } catch (err: any) {
      let msg = err?.response?.data?.detail || err?.response?.data?.message || err.message || "An error occurred";
      if (msg.includes("429")) {
        msg = "AI Rate Limit Reached. Please wait 60 seconds and try again.";
      }
      setError(msg);
    } finally {
      setLoading(false);
      setQuery("");
    }
  };

  const handleExport = async (format: "csv" | "json") => {
    if (!currentDashboard?.data_results?.rows) return;
    try {
      await exportData(currentDashboard.data_results.rows, format, "insightflow_export");
    } catch (err) {
      console.error("Export failed", err);
    }
  };

  return (
    <div className="min-h-screen" style={{ backgroundColor: "#F8FAFB" }}>
      {/* Top Bar */}
      <header
        className="sticky top-0 z-30 px-6 py-4 flex items-center justify-between backdrop-blur-md"
        style={{ backgroundColor: "rgba(248,250,251,0.85)", borderBottom: "1px solid #E2E8F0" }}
      >
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg flex items-center justify-center md:hidden" style={{ backgroundColor: "#FDC500" }}>
            <Sparkles size={18} style={{ color: "#00296B" }} />
          </div>
          <h1 className="text-lg font-bold" style={{ color: "#00296B" }}>
            InsightFlow <span className="font-normal text-sm" style={{ color: "#64748B" }}>AI</span>
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleShare}
            disabled={!currentDashboard}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold transition-all hover:scale-105 disabled:opacity-40 disabled:cursor-not-allowed"
            style={{ backgroundColor: currentDashboard ? "#00509D" : "#E2E8F0", color: currentDashboard ? "#fff" : "#94A3B8" }}
            title="Share Dashboard (Feature 19)"
          >
            <Share2 size={14} /> Share
          </button>
          <button
            onClick={() => setShowGuide(true)}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold transition-all hover:bg-yellow-50"
            style={{ border: "1px solid #FDC500", color: "#00296B" }}
            title="Site Highlights (Feature 23)"
          >
            <HelpCircle size={14} /> Guide
          </button>
          <button
            onClick={() => setShowUpload(!showUpload)}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors"
            style={{ backgroundColor: showUpload ? "#00509D" : "#EFF6FF", color: showUpload ? "#fff" : "#00509D" }}
          >
            <Database size={14} /> Upload CSV
          </button>
        </div>
      </header>

      {/* Site Guide Modal (Feature 23) */}
      <AnimatePresence>
        {showGuide && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center"
            style={{ backgroundColor: "rgba(0,41,107,0.5)", backdropFilter: "blur(4px)" }}
            onClick={() => setShowGuide(false)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ type: "spring", damping: 25, stiffness: 300 }}
              className="rounded-2xl p-6 max-w-lg w-full mx-4 relative"
              style={{ backgroundColor: "#fff", boxShadow: "0 25px 50px rgba(0,41,107,0.25)" }}
              onClick={(e) => e.stopPropagation()}
            >
              <button
                onClick={() => setShowGuide(false)}
                className="absolute top-4 right-4 p-1 rounded-full transition-colors hover:bg-gray-100"
              >
                <X size={18} style={{ color: "#64748B" }} />
              </button>

              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ backgroundColor: "#FDC500" }}>
                  <Sparkles size={20} style={{ color: "#00296B" }} />
                </div>
                <div>
                  <h3 className="text-lg font-bold" style={{ color: "#00296B" }}>InsightFlow Guide</h3>
                  <p className="text-xs" style={{ color: "#64748B" }}>Your AI-powered BI platform</p>
                </div>
              </div>

              <div className="space-y-3">
                {[
                  { icon: "📊", title: "Dashboard", desc: "Ask any question in natural language and get instant visualizations with 12+ chart types." },
                  { icon: "💡", title: "AI Insights", desc: "Every query generates bold-highlighted insights, anomalies, and actionable recommendations." },
                  { icon: "📤", title: "Upload Data", desc: "Upload CSV files — data is auto-cleaned, types are inferred, and tables persist uniquely." },
                  { icon: "🔗", title: "Share", desc: "After a query, click Share to copy a dashboard link. Your team can open the same view." },
                  { icon: "🗂️", title: "Query History", desc: "Past queries are saved and used to give you smarter suggestions next time." },
                  { icon: "👍", title: "Feedback", desc: "Use thumbs up/down on insights to help the AI learn what matters to you." },
                ].map((item, i) => (
                  <div key={i} className="flex items-start gap-3 p-3 rounded-lg" style={{ backgroundColor: "#F8FAFB" }}>
                    <span className="text-lg">{item.icon}</span>
                    <div>
                      <p className="text-sm font-semibold" style={{ color: "#00296B" }}>{item.title}</p>
                      <p className="text-xs" style={{ color: "#64748B" }}>{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>

              <button
                onClick={() => setShowGuide(false)}
                className="w-full mt-4 py-2.5 rounded-xl text-sm font-bold transition-all hover:scale-[1.02]"
                style={{ backgroundColor: "#FDC500", color: "#00296B" }}
              >
                Got it, let&apos;s explore!
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <main className="max-w-6xl mx-auto px-4 py-6 space-y-6">
        {/* Upload Zone */}
        <AnimatePresence>
          {showUpload && (
            <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }}>
              <UploadZone onUploadComplete={() => { setShowUpload(false); getSuggestions().then((r) => setSuggestions(r.suggestions)).catch(() => {}); }} />
            </motion.div>
          )}
        </AnimatePresence>

        {/* Query Input */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="rounded-2xl p-6 relative overflow-hidden"
          style={{ background: "linear-gradient(135deg, #00296B 0%, #003F88 50%, #00509D 100%)" }}
        >
          <div className="relative z-10">
            <h2 className="text-xl font-bold mb-1" style={{ color: "#FDC500" }}>
              What would you like to analyze?
            </h2>
            <p className="text-sm mb-5" style={{ color: "#B0C4DE" }}>
              Ask any business question in natural language
            </p>
            <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }} className="flex gap-3">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., Show revenue by campaign type..."
                disabled={isLoading}
                className="flex-1 px-4 py-3 rounded-xl text-sm outline-none transition-shadow focus:ring-2"
                style={{ backgroundColor: "rgba(255,255,255,0.12)", color: "#fff", border: "1px solid rgba(255,255,255,0.2)" }}
              />
              <button
                type="submit"
                disabled={isLoading || !query.trim()}
                className="px-6 py-3 rounded-xl text-sm font-bold flex items-center gap-2 transition-all disabled:opacity-40"
                style={{ backgroundColor: "#FDC500", color: "#00296B" }}
              >
                {isLoading ? (
                  <span className="animate-spin inline-block w-4 h-4 border-2 border-current border-t-transparent rounded-full" />
                ) : (
                  <Send size={16} />
                )}
                {isLoading ? "Analyzing..." : "Analyze"}
              </button>
            </form>

            {/* Suggestion Pills */}
            {!currentDashboard && suggestions.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {suggestions.slice(0, 6).map((s, i) => (
                  <button
                    key={i}
                    onClick={() => { setQuery(s); handleSubmit(s); }}
                    className="px-3 py-1.5 rounded-full text-xs font-medium transition-all"
                    style={{ backgroundColor: "rgba(253,197,0,0.15)", color: "#FDC500", border: "1px solid rgba(253,197,0,0.25)" }}
                    onMouseEnter={(e) => { e.currentTarget.style.backgroundColor = "rgba(253,197,0,0.3)"; }}
                    onMouseLeave={(e) => { e.currentTarget.style.backgroundColor = "rgba(253,197,0,0.15)"; }}
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="absolute -top-20 -right-20 w-60 h-60 rounded-full opacity-10" style={{ backgroundColor: "#FDC500" }} />
          <div className="absolute -bottom-10 -left-10 w-40 h-40 rounded-full opacity-5" style={{ backgroundColor: "#FFD500" }} />
        </motion.div>

        {/* Error */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}
              className="rounded-xl p-4 flex items-start gap-3"
              style={{ backgroundColor: "#FEF2F2", border: "1px solid #FECACA" }}
            >
              <span className="text-lg">⚠️</span>
              <p className="text-sm font-medium" style={{ color: "#991B1B" }}>{error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Dashboard Result */}
        <AnimatePresence>
          {currentDashboard && currentDashboard.status === "success" && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }} className="space-y-5">
              <div className="rounded-xl p-5 flex flex-wrap items-center justify-between gap-3"
                style={{ backgroundColor: "#fff", boxShadow: "0 2px 8px rgba(0,41,107,0.1)" }}>
                <div>
                  <p className="text-sm font-semibold" style={{ color: "#00296B" }}>
                    {currentDashboard.query_metadata.original_query}
                  </p>
                  <div className="flex items-center gap-4 mt-1.5 text-xs" style={{ color: "#64748B" }}>
                    <span className="flex items-center gap-1"><Clock size={12} /> {formatDuration(currentDashboard.generation_time_ms)}</span>
                    <span className="flex items-center gap-1"><Database size={12} /> {currentDashboard.data_results.row_count} rows</span>
                    <span className="px-2 py-0.5 rounded-full" style={{ backgroundColor: "#DBEAFE", color: "#1E40AF" }}>
                      {currentDashboard.chart_config.type.replace(/_/g, " ")}
                    </span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => setShowSQL(!showSQL)}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors"
                    style={{ backgroundColor: "#F1F5F9", color: showSQL ? "#00296B" : "#64748B", border: showSQL ? "1px solid #00296B" : "1px solid transparent" }}>
                    <Code2 size={13} /> SQL
                  </button>
                  <button onClick={() => handleExport("csv")}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium" style={{ backgroundColor: "#F1F5F9", color: "#64748B" }}>
                    <Download size={13} /> CSV
                  </button>
                  <button onClick={() => handleExport("json")}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium" style={{ backgroundColor: "#F1F5F9", color: "#64748B" }}>
                    <Download size={13} /> JSON
                  </button>
                </div>
              </div>

              <AnimatePresence>
                {showSQL && (
                  <motion.pre initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }}
                    className="rounded-xl p-4 text-xs overflow-auto"
                    style={{ backgroundColor: "#1E293B", color: "#E2E8F0", fontFamily: "monospace" }}>
                    {currentDashboard.sql_generated.query_text}
                  </motion.pre>
                )}
              </AnimatePresence>

              <ChartRenderer
                type={currentDashboard.chart_config.type as ChartType}
                data={currentDashboard.chart_config.data}
                config={currentDashboard.chart_config.config}
                colors={currentDashboard.chart_config.colors}
              />
              <InsightPanel insights={currentDashboard.insights} />
              <SuggestionsCarousel
                suggestions={currentDashboard.suggestions}
                onSelect={(s) => { setQuery(s); handleSubmit(s); }}
              />
            </motion.div>
          )}
        </AnimatePresence>

        {/* Empty State */}
        {!currentDashboard && !isLoading && !error && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className="text-center py-16">
            <div className="w-20 h-20 mx-auto rounded-2xl flex items-center justify-center mb-4" style={{ backgroundColor: "#EFF6FF" }}>
              <Sparkles size={32} style={{ color: "#00509D" }} />
            </div>
            <h3 className="text-lg font-semibold" style={{ color: "#00296B" }}>Ready to explore your data</h3>
            <p className="text-sm mt-2 max-w-md mx-auto" style={{ color: "#64748B" }}>
              Type a natural language question above, or click one of the suggestions to get started.
              Upload your own CSV dataset or use the pre-loaded Nykaa marketing data.
            </p>
          </motion.div>
        )}
      </main>
    </div>
  );
}
