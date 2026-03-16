"use client";

import React from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { CHART_COLORS } from "@/utils/colors";
import { formatNumber } from "@/utils/formatting";

interface Props {
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
  colors?: string[];
}

export default function HistogramChart({ data, config, colors = [...CHART_COLORS] }: Props) {
  const valueKey = (config.valueKey as string) || Object.keys(data[0] || {})[0];
  const bins = (config.bins as number) || 15;

  /* Build histogram bins from raw values */
  const values = data.map((d) => Number(d[valueKey]) || 0).filter((v) => !isNaN(v));
  const min = Math.min(...values);
  const max = Math.max(...values);
  const binWidth = (max - min) / bins || 1;

  const buckets: { range: string; count: number }[] = [];
  for (let i = 0; i < bins; i++) {
    const lo = min + i * binWidth;
    const hi = lo + binWidth;
    const count = values.filter((v) => v >= lo && (i === bins - 1 ? v <= hi : v < hi)).length;
    buckets.push({ range: `${formatNumber(lo)}`, count });
  }

  return (
    <ResponsiveContainer width="100%" height={350}>
      <BarChart data={buckets} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
        <XAxis dataKey="range" tick={{ fill: "#64748B", fontSize: 11 }} angle={-30} textAnchor="end" height={60} />
        <YAxis tick={{ fill: "#64748B", fontSize: 12 }} />
        <Tooltip
          contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
        />
        <Bar dataKey="count" fill={colors[0]} radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
