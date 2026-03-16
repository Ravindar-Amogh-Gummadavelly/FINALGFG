"use client";

import React, { useEffect, useState } from "react";
import { BarChart3, TrendingUp, PieChart, ArrowUpRight, Database, RefreshCcw } from "lucide-react";
import { motion } from "framer-motion";
import { getAnalytics } from "@/utils/api";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
} from "recharts";

interface AnalyticsData {
  total_queries: number;
  total_datasets: number;
  total_rows: number;
  recent_queries: { query: string; table: string; timestamp: string }[];
  daily_volume: { day: string; count: number }[];
  top_queries: { query: string; count: number }[];
}

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const fetchAnalytics = async () => {
    setIsLoading(true);
    try {
      const res = await getAnalytics();
      setData(res);
    } catch (err) {
      console.error("Failed to fetch analytics:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const metrics = [
    {
      label: "Total Queries Run",
      value: data ? data.total_queries.toLocaleString() : "—",
      icon: BarChart3,
      color: "#003F88",
    },
    {
      label: "Active Datasets",
      value: data ? data.total_datasets.toLocaleString() : "—",
      icon: Database,
      color: "#FDC500",
    },
    {
      label: "Total Data Rows",
      value: data ? data.total_rows.toLocaleString() : "—",
      icon: PieChart,
      color: "#00296B",
    },
  ];

  return (
    <div className="min-h-screen p-6" style={{ backgroundColor: "#F8FAFB" }}>
      <header className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold mb-1" style={{ color: "#00296B" }}>System Analytics</h1>
          <p className="text-sm" style={{ color: "#64748B" }}>Real-time usage metrics and system performance.</p>
        </div>
        <button
          onClick={fetchAnalytics}
          className="p-2 rounded-lg border hover:bg-slate-50 transition-colors"
          title="Refresh"
        >
          <RefreshCcw size={16} className={isLoading ? "animate-spin" : ""} />
        </button>
      </header>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {metrics.map((m, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm"
          >
            <div className="flex justify-between items-start mb-4">
              <div className="p-3 rounded-xl" style={{ backgroundColor: `${m.color}10` }}>
                <m.icon size={20} style={{ color: m.color }} />
              </div>
              {data && data.total_queries > 0 && (
                <span className="text-xs font-bold text-green-600 flex items-center gap-1">
                  Live <ArrowUpRight size={12} />
                </span>
              )}
            </div>
            <p className="text-xs font-bold uppercase tracking-wider mb-1" style={{ color: "#64748B" }}>{m.label}</p>
            <h2 className="text-2xl font-bold" style={{ color: "#00296B" }}>
              {isLoading ? (
                <span className="inline-block w-16 h-7 rounded bg-slate-100 animate-pulse" />
              ) : (
                m.value
              )}
            </h2>
          </motion.div>
        ))}
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Query Volume Chart */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm"
        >
          <h3 className="text-sm font-bold mb-4" style={{ color: "#00296B" }}>Query Volume (Last 30 Days)</h3>
          {data && data.daily_volume.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={data.daily_volume}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="day" tick={{ fontSize: 10 }} tickFormatter={(v) => v.slice(5)} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#003F88" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[250px] text-sm" style={{ color: "#94A3B8" }}>
              {isLoading ? "Loading..." : "No query data yet. Run some queries on the Dashboard!"}
            </div>
          )}
        </motion.div>

        {/* Top Queries */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm"
        >
          <h3 className="text-sm font-bold mb-4" style={{ color: "#00296B" }}>Top Queries</h3>
          {data && data.top_queries.length > 0 ? (
            <div className="space-y-3">
              {data.top_queries.map((q, i) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg" style={{ backgroundColor: "#F8FAFB" }}>
                  <div className="flex items-center gap-3">
                    <span className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold" style={{ backgroundColor: "#DBEAFE", color: "#1E40AF" }}>
                      {i + 1}
                    </span>
                    <p className="text-xs font-medium" style={{ color: "#0F172A" }}>{q.query}</p>
                  </div>
                  <span className="text-xs font-bold px-2 py-0.5 rounded-full" style={{ backgroundColor: "#FEF3C7", color: "#92400E" }}>
                    {q.count}×
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex items-center justify-center h-[250px] text-sm" style={{ color: "#94A3B8" }}>
              {isLoading ? "Loading..." : "No queries recorded yet."}
            </div>
          )}
        </motion.div>
      </div>

      {/* Recent Queries Table */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden"
      >
        <div className="p-4 border-b">
          <h3 className="text-sm font-bold" style={{ color: "#00296B" }}>Recent Queries</h3>
        </div>
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-xs" style={{ color: "#64748B" }}>
            <tr>
              <th className="px-6 py-3 font-medium">Query</th>
              <th className="px-6 py-3 font-medium">Table</th>
              <th className="px-6 py-3 font-medium">Timestamp</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr><td colSpan={3} className="px-6 py-8 text-center text-slate-400">Loading...</td></tr>
            ) : data && data.recent_queries.length > 0 ? (
              data.recent_queries.map((q, i) => (
                <tr key={i} className="hover:bg-slate-50/50">
                  <td className="px-6 py-3 text-xs" style={{ color: "#0F172A" }}>{q.query}</td>
                  <td className="px-6 py-3 text-xs" style={{ color: "#64748B" }}>{q.table || "—"}</td>
                  <td className="px-6 py-3 text-xs" style={{ color: "#64748B" }}>{q.timestamp || "—"}</td>
                </tr>
              ))
            ) : (
              <tr><td colSpan={3} className="px-6 py-8 text-center text-slate-400">No queries recorded yet.</td></tr>
            )}
          </tbody>
        </table>
      </motion.div>
    </div>
  );
}
