"use client";

import React from "react";
import {
  ResponsiveContainer,
  LineChart as RLineChart,
  Line,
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

export default function LineChartComponent({ data, config, colors = [...CHART_COLORS] }: Props) {
  const xKey = (config.xKey as string) || Object.keys(data[0] || {})[0] || "x";
  const yKeys: string[] = (config.yKeys as string[]) || Object.keys(data[0] || {}).filter((k) => k !== xKey);

  return (
    <ResponsiveContainer width="100%" height={350}>
      <RLineChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
        <XAxis dataKey={xKey} tick={{ fill: "#64748B", fontSize: 12 }} />
        <YAxis tick={{ fill: "#64748B", fontSize: 12 }} tickFormatter={(v) => formatNumber(v)} />
        <Tooltip
          contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
          formatter={(value: number) => formatNumber(value)}
        />
        <Legend />
        {yKeys.map((key, i) => (
          <Line
            key={key}
            type="monotone"
            dataKey={key}
            stroke={colors[i % colors.length]}
            strokeWidth={2}
            dot={{ r: 3 }}
            activeDot={{ r: 6 }}
          />
        ))}
      </RLineChart>
    </ResponsiveContainer>
  );
}
