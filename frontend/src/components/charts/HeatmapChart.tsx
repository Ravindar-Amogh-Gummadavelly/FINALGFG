"use client";

import React from "react";
import { CHART_COLORS } from "@/utils/colors";
import { formatNumber } from "@/utils/formatting";

interface Props {
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
  colors?: string[];
}

export default function HeatmapChart({ data, config, colors = [...CHART_COLORS] }: Props) {
  const xKey = (config.xKey as string) || Object.keys(data[0] || {})[0];
  const yKey = (config.yKey as string) || Object.keys(data[0] || {})[1];
  const valueKey = (config.valueKey as string) || Object.keys(data[0] || {})[2];

  const xValues = [...new Set(data.map((d) => String(d[xKey])))];
  const yValues = [...new Set(data.map((d) => String(d[yKey])))];

  const valueMap: Record<string, number> = {};
  let minVal = Infinity,
    maxVal = -Infinity;
  data.forEach((d) => {
    const key = `${d[xKey]}_${d[yKey]}`;
    const val = Number(d[valueKey]) || 0;
    valueMap[key] = val;
    minVal = Math.min(minVal, val);
    maxVal = Math.max(maxVal, val);
  });

  const getColor = (val: number) => {
    const ratio = maxVal === minVal ? 0.5 : (val - minVal) / (maxVal - minVal);
    const r = Math.round(0 + ratio * 0);
    const g = Math.round(41 + ratio * (80 - 41));
    const b = Math.round(107 + ratio * (157 - 107));
    return `rgba(${r}, ${g}, ${b}, ${0.2 + ratio * 0.8})`;
  };

  return (
    <div className="overflow-auto">
      <table className="w-full" style={{ borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th className="px-3 py-2 text-xs font-semibold" style={{ color: "#64748B" }}></th>
            {xValues.map((x) => (
              <th key={x} className="px-3 py-2 text-xs font-semibold text-center" style={{ color: "#64748B" }}>
                {x}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {yValues.map((y) => (
            <tr key={y}>
              <td className="px-3 py-2 text-xs font-semibold" style={{ color: "#64748B" }}>
                {y}
              </td>
              {xValues.map((x) => {
                const val = valueMap[`${x}_${y}`] ?? 0;
                return (
                  <td
                    key={x}
                    className="px-3 py-2 text-center text-xs font-medium rounded"
                    style={{ backgroundColor: getColor(val), color: "#0F172A" }}
                    title={`${x} × ${y}: ${formatNumber(val)}`}
                  >
                    {formatNumber(val)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
