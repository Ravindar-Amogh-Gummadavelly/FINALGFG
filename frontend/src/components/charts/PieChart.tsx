"use client";

import React from "react";
import {
  ResponsiveContainer,
  PieChart as RPieChart,
  Pie,
  Cell,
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

export default function PieChartComponent({ data, config, colors = [...CHART_COLORS] }: Props) {
  const nameKey = (config.nameKey as string) || Object.keys(data[0] || {})[0] || "name";
  const valueKey = (config.valueKey as string) || Object.keys(data[0] || {})[1] || "value";

  return (
    <ResponsiveContainer width="100%" height={350}>
      <RPieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          outerRadius={120}
          innerRadius={60}
          dataKey={valueKey}
          nameKey={nameKey}
          label={({ name, percent }) => `${name}: ${((percent || 0) * 100).toFixed(0)}%`}
          labelLine={{ stroke: "#64748B" }}
        >
          {data.map((_, i) => (
            <Cell key={i} fill={colors[i % colors.length]} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ backgroundColor: "#fff", border: "1px solid #E2E8F0", borderRadius: 8 }}
          formatter={(value: any) => formatNumber(value)}
        />
        <Legend />
      </RPieChart>
    </ResponsiveContainer>
  );
}
