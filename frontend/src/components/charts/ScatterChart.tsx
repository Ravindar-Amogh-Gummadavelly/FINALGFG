"use client";

import React from "react";
import {
  ResponsiveContainer,
  ScatterChart as RScatterChart,
  Scatter,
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

export default function ScatterChartComponent({ data, config, colors = [...CHART_COLORS] }: Props) {
  const xKey = (config.xKey as string) || Object.keys(data[0] || {})[0] || "x";
  const yKey = (config.yKey as string) || Object.keys(data[0] || {})[1] || "y";

  return (
    <ResponsiveContainer width="100%" height={350}>
      <RScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
        <XAxis type="number" dataKey={xKey} name={xKey} tick={{ fill: "#64748B", fontSize: 12 }} tickFormatter={(v) => formatNumber(v)} />
        <YAxis type="number" dataKey={yKey} name={yKey} tick={{ fill: "#64748B", fontSize: 12 }} tickFormatter={(v) => formatNumber(v)} />
        <Tooltip
          contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
          formatter={(value: number) => formatNumber(value)}
        />
        <Legend />
        <Scatter name={`${xKey} vs ${yKey}`} data={data} fill={colors[0]} />
      </RScatterChart>
    </ResponsiveContainer>
  );
}
