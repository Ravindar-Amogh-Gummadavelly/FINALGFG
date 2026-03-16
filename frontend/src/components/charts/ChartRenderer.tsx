"use client";

import React from "react";
import type { ChartType } from "@/types";
import dynamic from "next/dynamic";

/* Lazy-load every chart to keep initial bundle small */
const LineChart = dynamic(() => import("./LineChart"), { ssr: false });
const BarChart = dynamic(() => import("./BarChart"), { ssr: false });
const PieChart = dynamic(() => import("./PieChart"), { ssr: false });
const AreaChart = dynamic(() => import("./AreaChart"), { ssr: false });
const ScatterChart = dynamic(() => import("./ScatterChart"), { ssr: false });
const HistogramChart = dynamic(() => import("./HistogramChart"), { ssr: false });
const HeatmapChart = dynamic(() => import("./HeatmapChart"), { ssr: false });
const KPICard = dynamic(() => import("./KPICard"), { ssr: false });
const DataTable = dynamic(() => import("./DataTable"), { ssr: false });

const chartMap: Record<ChartType, React.ComponentType<any>> = {
  line_chart: LineChart,
  multi_line: LineChart,
  bar_chart: BarChart,
  horizontal_bar: BarChart,
  grouped_bar: BarChart,
  pie_chart: PieChart,
  area_chart: AreaChart,
  stacked_area: AreaChart,
  scatter_plot: ScatterChart,
  histogram: HistogramChart,
  heatmap: HeatmapChart,
  kpi_card: KPICard,
  table_view: DataTable,
};

interface Props {
  type: ChartType;
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
  colors?: string[];
}

export default function ChartRenderer({ type, data, config, colors }: Props) {
  const Chart = chartMap[type] || DataTable;

  return (
    <div className="w-full bg-white rounded-xl p-4" style={{ boxShadow: "0 2px 8px rgba(0,41,107,0.1)" }}>
      <Chart data={data} config={config} colors={colors} />
    </div>
  );
}
