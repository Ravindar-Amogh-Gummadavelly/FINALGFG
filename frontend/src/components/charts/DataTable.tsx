"use client";

import React, { useState, useMemo } from "react";
import { ChevronUp, ChevronDown } from "lucide-react";
import { formatNumber } from "@/utils/formatting";

interface Props {
  data: Record<string, unknown>[];
  config: Record<string, unknown>;
}

export default function DataTable({ data, config }: Props) {
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");
  const [page, setPage] = useState(0);
  const pageSize = 15;

  const columns = useMemo(() => (data.length > 0 ? Object.keys(data[0]) : []), [data]);

  const sorted = useMemo(() => {
    if (!sortKey) return data;
    return [...data].sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];
      if (typeof aVal === "number" && typeof bVal === "number") {
        return sortDir === "asc" ? aVal - bVal : bVal - aVal;
      }
      return sortDir === "asc"
        ? String(aVal).localeCompare(String(bVal))
        : String(bVal).localeCompare(String(aVal));
    });
  }, [data, sortKey, sortDir]);

  const paged = sorted.slice(page * pageSize, (page + 1) * pageSize);
  const totalPages = Math.ceil(data.length / pageSize);

  const toggleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("asc");
    }
  };

  return (
    <div className="overflow-auto max-h-[500px]">
      <table className="w-full text-sm" style={{ borderCollapse: "collapse" }}>
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col}
                onClick={() => toggleSort(col)}
                className="sticky top-0 z-10 px-4 py-3 text-left font-semibold cursor-pointer select-none transition-colors hover:bg-gray-50"
                style={{
                  backgroundColor: "#00296B",
                  color: "#FDC500",
                  borderBottom: "2px solid #003F88",
                }}
              >
                <div className="flex items-center gap-1">
                  {col.replace(/_/g, " ")}
                  {sortKey === col &&
                    (sortDir === "asc" ? <ChevronUp size={14} /> : <ChevronDown size={14} />)}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {paged.map((row, i) => (
            <tr
              key={i}
              className="transition-colors hover:bg-blue-50/50"
              style={{ borderBottom: "1px solid #E2E8F0" }}
            >
              {columns.map((col) => (
                <td key={col} className="px-4 py-2.5" style={{ color: "#0F172A" }}>
                  {typeof row[col] === "number" ? formatNumber(row[col] as number) : String(row[col] ?? "")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>

      {totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t" style={{ borderColor: "#E2E8F0" }}>
          <span className="text-sm" style={{ color: "#64748B" }}>
            Page {page + 1} of {totalPages} ({data.length} rows)
          </span>
          <div className="flex gap-2">
            <button
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              disabled={page === 0}
              className="px-3 py-1 rounded text-sm font-medium disabled:opacity-40 transition-colors"
              style={{ backgroundColor: "#00509D", color: "#fff" }}
            >
              Previous
            </button>
            <button
              onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              disabled={page >= totalPages - 1}
              className="px-3 py-1 rounded text-sm font-medium disabled:opacity-40 transition-colors"
              style={{ backgroundColor: "#00509D", color: "#fff" }}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
