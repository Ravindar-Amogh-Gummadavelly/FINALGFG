"use client";

import React from "react";
import { motion } from "framer-motion";
import { formatNumber, formatCurrency } from "@/utils/formatting";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

interface Props {
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
}

export default function KPICard({ data, config }: Props) {
  const metricName = (config.metric_name as string) || "Value";
  const value = (config.value as number) ?? (data[0] ? Object.values(data[0])[0] as number : 0);
  const isRevenue = metricName.toLowerCase().includes("revenue") || metricName.toLowerCase().includes("cost");

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ duration: 0.5, type: "spring" }}
      className="flex flex-col items-center justify-center py-12"
    >
      <p className="text-sm font-medium tracking-wider uppercase" style={{ color: "#64748B" }}>
        {metricName.replace(/_/g, " ")}
      </p>
      <p className="mt-2 text-5xl font-bold" style={{ color: "#00296B" }}>
        {isRevenue ? formatCurrency(value) : formatNumber(value)}
      </p>
      <div className="mt-4 flex items-center gap-2 text-sm" style={{ color: "#10B981" }}>
        <TrendingUp size={16} />
        <span>Current value</span>
      </div>
    </motion.div>
  );
}
