"use client";

import React from "react";
import {
  ResponsiveContainer,
  BarChart as RBarChart,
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

export default function BarChartComponent({ data, config, colors = [...CHART_COLORS] }: Props) {
  const isHorizontal = config.layout === "vertical";
  const xKey = (config.xKey as string) || (config.yKey as string) || Object.keys(data[0] || {})[0] || "x";
  const yKeys: string[] =
    (config.yKeys as string[]) ||
    (config.valueKey ? [config.valueKey as string] : Object.keys(data[0] || {}).filter((k) => k !== xKey));

  if (isHorizontal) {
    return (
      <ResponsiveContainer width="100%" height={Math.max(350, data.length * 40)}>
        <RBarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
          <XAxis type="number" tick={{ fill: "#64748B", fontSize: 12 }} tickFormatter={(v) => formatNumber(v)} />
          <YAxis type="category" dataKey={xKey} tick={{ fill: "#64748B", fontSize: 12 }} width={70} />
          <Tooltip
            contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
            formatter={(value: any) => formatNumber(value)}
          />
          <Legend />
          {yKeys.map((key, i) => (
            <Bar key={key} dataKey={key} fill={colors[i % colors.length]} radius={[0, 4, 4, 0]} barSize={config.barSize as number || 30} />
          ))}
        </RBarChart>
      </ResponsiveContainer>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={350}>
      <RBarChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
        <XAxis dataKey={xKey} tick={{ fill: "#64748B", fontSize: 12 }} />
        <YAxis tick={{ fill: "#64748B", fontSize: 12 }} tickFormatter={(v) => formatNumber(v)} />
        <Tooltip
          contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
          formatter={(value: any) => formatNumber(value)}
        />
        <Legend />
        {yKeys.map((key, i) => (
          <Bar key={key} dataKey={key} fill={colors[i % colors.length]} radius={[4, 4, 0, 0]} barSize={config.barSize as number || 40} />
        ))}
      </RBarChart>
    </ResponsiveContainer>
  );
}
