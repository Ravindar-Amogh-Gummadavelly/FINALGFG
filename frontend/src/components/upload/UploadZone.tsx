"use client";

import React, { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { motion, AnimatePresence } from "framer-motion";
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import { uploadCSV } from "@/utils/api";
import type { UploadResponse } from "@/types";

interface Props {
  onUploadComplete?: (result: UploadResponse) => void;
}

export default function UploadZone({ onUploadComplete }: Props) {
  const [status, setStatus] = useState<"idle" | "uploading" | "success" | "error">("idle");
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState("");

  const onDrop = useCallback(async (files: File[]) => {
    const file = files[0];
    if (!file) return;

    setStatus("uploading");
    setErrorMsg("");

    try {
      const res = await uploadCSV(file);
      setResult(res);
      setStatus("success");
      onUploadComplete?.(res);
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err.message || "Upload failed");
      setStatus("error");
    }
  }, [onUploadComplete]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"] },
    maxFiles: 1,
    maxSize: 50 * 1024 * 1024,
  });

  return (
    <div className="rounded-xl p-5 bg-white" style={{ boxShadow: "0 2px 8px rgba(0,41,107,0.1)" }}>
      <h3 className="text-base font-semibold mb-3" style={{ color: "#00296B" }}>
        Upload Dataset
      </h3>

      <div
        {...getRootProps()}
        className="border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all"
        style={{
          borderColor: isDragActive ? "#00509D" : "#E2E8F0",
          backgroundColor: isDragActive ? "#EFF6FF" : "#F8FAFB",
        }}
      >
        <input {...getInputProps()} />

        <AnimatePresence mode="wait">
          {status === "idle" && (
            <motion.div key="idle" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <Upload size={36} className="mx-auto mb-3" style={{ color: "#00509D" }} />
              <p className="text-sm font-medium" style={{ color: "#0F172A" }}>
                Drag & drop your CSV here
              </p>
              <p className="text-xs mt-1" style={{ color: "#64748B" }}>
                or click to browse · Max 50MB
              </p>
            </motion.div>
          )}

          {status === "uploading" && (
            <motion.div key="loading" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <Loader2 size={36} className="mx-auto mb-3 animate-spin" style={{ color: "#00509D" }} />
              <p className="text-sm font-medium" style={{ color: "#0F172A" }}>Processing your file...</p>
            </motion.div>
          )}

          {status === "success" && result && (
            <motion.div key="success" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <CheckCircle size={36} className="mx-auto mb-3" style={{ color: "#10B981" }} />
              <p className="text-sm font-medium" style={{ color: "#0F172A" }}>
                {result.table_name} · {result.row_count} rows loaded
              </p>
              <p className="text-xs mt-1" style={{ color: "#64748B" }}>
                {result.metadata.dimensions.length} dimensions · {result.metadata.measures.length} measures
              </p>
            </motion.div>
          )}

          {status === "error" && (
            <motion.div key="error" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <AlertCircle size={36} className="mx-auto mb-3" style={{ color: "#EF4444" }} />
              <p className="text-sm font-medium" style={{ color: "#EF4444" }}>{errorMsg}</p>
              <p className="text-xs mt-1" style={{ color: "#64748B" }}>Click to try again</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
