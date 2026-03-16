/* ========== Number & Currency Formatting Utilities ========== */

export function formatNumber(value: number | string | null | undefined): string {
  if (value === null || value === undefined) return "";
  const numValue = typeof value === "string" ? parseFloat(value) : value;
  if (typeof numValue !== "number" || isNaN(numValue)) return String(value);

  if (Math.abs(numValue) >= 1_000_000) return `${(numValue / 1_000_000).toFixed(1)}M`;
  if (Math.abs(numValue) >= 1_000) return `${(numValue / 1_000).toFixed(1)}K`;
  if (Number.isInteger(numValue)) return numValue.toLocaleString();
  return numValue.toFixed(2);
}

export function formatCurrency(value: number | string | null | undefined): string {
  if (value === null || value === undefined) return "";
  const numValue = typeof value === "string" ? parseFloat(value) : value;
  if (typeof numValue !== "number" || isNaN(numValue)) return String(value);

  if (Math.abs(numValue) >= 1_000_000) return `₹${(numValue / 1_000_000).toFixed(1)}M`;
  if (Math.abs(numValue) >= 1_000) return `₹${(numValue / 1_000).toFixed(1)}K`;
  return `₹${numValue.toFixed(2)}`;
}

export function formatPercent(value: number | string | null | undefined): string {
  if (value === null || value === undefined) return "";
  const numValue = typeof value === "string" ? parseFloat(value) : value;
  if (typeof numValue !== "number" || isNaN(numValue)) return String(value);
  return `${numValue.toFixed(1)}%`;
}

export function formatDuration(ms: number): string {
  if (ms < 1000) return `${ms}ms`;
  return `${(ms / 1000).toFixed(1)}s`;
}
