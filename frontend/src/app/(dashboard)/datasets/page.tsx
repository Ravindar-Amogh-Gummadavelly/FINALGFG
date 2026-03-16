"use client";

import React, { useEffect, useState } from "react";
import { Database, Search, FileText, Calendar, RefreshCcw, Trash2, ExternalLink, AlertCircle } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { getDatasets, deleteDataset } from "@/utils/api";
import { useRouter } from "next/navigation";

interface DatasetInfo {
  name: string;
  rows: number;
  columns: number;
  size_kb: number;
  status: string;
}

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<DatasetInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const router = useRouter();

  const fetchDatasets = async () => {
    setIsLoading(true);
    try {
      const res = await getDatasets();
      setDatasets(res.datasets || []);
    } catch (err) {
      console.error("Failed to fetch datasets:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDatasets();
  }, []);

  const handleDelete = async (tableName: string) => {
    setIsDeleting(true);
    try {
      await deleteDataset(tableName);
      setDatasets((prev) => prev.filter((d) => d.name !== tableName));
      setDeleteTarget(null);
    } catch (err) {
      console.error("Delete failed:", err);
    } finally {
      setIsDeleting(false);
    }
  };

  const formatSize = (kb: number) => {
    if (kb >= 1024) return `${(kb / 1024).toFixed(1)} MB`;
    return `${kb.toFixed(1)} KB`;
  };

  const filtered = datasets.filter((d) =>
    d.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="min-h-screen p-6" style={{ backgroundColor: "#F8FAFB" }}>
      <header className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold mb-1" style={{ color: "#00296B" }}>Datasets</h1>
          <p className="text-sm" style={{ color: "#64748B" }}>
            Manage and explore your uploaded data sources. {datasets.length} table{datasets.length !== 1 ? "s" : ""} in database.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={fetchDatasets}
            className="p-2 rounded-lg border hover:bg-slate-50 transition-colors"
            title="Refresh"
          >
            <RefreshCcw size={16} className={isLoading ? "animate-spin" : ""} />
          </button>
          <button
            onClick={() => router.push("/upload")}
            className="px-4 py-2 rounded-lg text-sm font-bold"
            style={{ backgroundColor: "#FDC500", color: "#00296B" }}
          >
            + Upload New CSV
          </button>
        </div>
      </header>

      <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
        {/* Search Bar */}
        <div className="p-4 border-b flex items-center gap-4">
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search datasets..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg text-sm bg-slate-50 border-none outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>
        </div>

        {/* Table */}
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-slate-500 font-medium">
            <tr>
              <th className="px-6 py-3">Dataset Name</th>
              <th className="px-6 py-3">Rows</th>
              <th className="px-6 py-3">Columns</th>
              <th className="px-6 py-3">Size</th>
              <th className="px-6 py-3">Status</th>
              <th className="px-6 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr>
                <td colSpan={6} className="px-6 py-12 text-center text-slate-400">
                  <RefreshCcw size={24} className="animate-spin mx-auto mb-2 opacity-50" />
                  Loading datasets...
                </td>
              </tr>
            ) : filtered.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-6 py-12 text-center text-slate-400">
                  {searchQuery ? "No datasets match your search." : "No datasets found. Upload a CSV to get started."}
                </td>
              </tr>
            ) : (
              filtered.map((ds, i) => (
                <motion.tr
                  key={ds.name}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.03 }}
                  className="hover:bg-slate-50/50"
                >
                  <td className="px-6 py-4 font-medium flex items-center gap-3" style={{ color: "#003F88" }}>
                    <FileText size={18} className="text-slate-400" />
                    {ds.name}
                  </td>
                  <td className="px-6 py-4 text-slate-600 font-mono text-xs">{ds.rows.toLocaleString()}</td>
                  <td className="px-6 py-4 text-slate-600">{ds.columns}</td>
                  <td className="px-6 py-4 text-slate-600">{formatSize(ds.size_kb)}</td>
                  <td className="px-6 py-4">
                    <span
                      className="px-2 py-0.5 rounded-full text-[10px] font-bold"
                      style={{
                        backgroundColor: ds.status === "Active" ? "#DCFCE7" : "#FEF2F2",
                        color: ds.status === "Active" ? "#166534" : "#991B1B",
                      }}
                    >
                      {ds.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => router.push(`/dashboard?table=${ds.name}`)}
                        className="p-1.5 rounded-lg hover:bg-blue-50 transition-colors"
                        title="Open in Dashboard"
                      >
                        <ExternalLink size={14} style={{ color: "#003F88" }} />
                      </button>
                      <button
                        onClick={() => setDeleteTarget(ds.name)}
                        className="p-1.5 rounded-lg hover:bg-red-50 transition-colors"
                        title="Delete Dataset"
                      >
                        <Trash2 size={14} className="text-red-400" />
                      </button>
                    </div>
                  </td>
                </motion.tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Delete Confirmation Modal */}
      <AnimatePresence>
        {deleteTarget && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center"
            style={{ backgroundColor: "rgba(0,41,107,0.4)", backdropFilter: "blur(4px)" }}
            onClick={() => !isDeleting && setDeleteTarget(null)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-white rounded-2xl p-6 max-w-sm w-full mx-4 shadow-xl"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-full flex items-center justify-center bg-red-100">
                  <AlertCircle size={20} className="text-red-600" />
                </div>
                <div>
                  <h3 className="font-bold" style={{ color: "#00296B" }}>Delete Dataset?</h3>
                  <p className="text-xs" style={{ color: "#64748B" }}>This action cannot be undone.</p>
                </div>
              </div>
              <p className="text-sm mb-6" style={{ color: "#334155" }}>
                Are you sure you want to delete <span className="font-bold">{deleteTarget}</span>? All data will be permanently removed.
              </p>
              <div className="flex gap-3">
                <button
                  onClick={() => setDeleteTarget(null)}
                  disabled={isDeleting}
                  className="flex-1 py-2 rounded-xl text-sm font-medium border"
                >
                  Cancel
                </button>
                <button
                  onClick={() => handleDelete(deleteTarget)}
                  disabled={isDeleting}
                  className="flex-1 py-2 rounded-xl text-sm font-bold text-white disabled:opacity-50"
                  style={{ backgroundColor: "#DC2626" }}
                >
                  {isDeleting ? "Deleting..." : "Delete"}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
