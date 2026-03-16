"use client";

import React from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Upload, Database, ArrowLeft } from "lucide-react";
import UploadZone from "@/components/upload/UploadZone";

export default function UploadPage() {
  const router = useRouter();

  return (
    <div className="min-h-screen p-6" style={{ backgroundColor: "#F8FAFB" }}>
      <button
        onClick={() => router.back()}
        className="flex items-center gap-2 text-sm font-medium mb-8 transition-colors"
        style={{ color: "#00509D" }}
      >
        <ArrowLeft size={16} /> Back
      </button>

      <div className="max-w-4xl mx-auto space-y-8">
        <header>
          <h1 className="text-2xl font-bold mb-2" style={{ color: "#00296B" }}>
            Upload Dataset
          </h1>
          <p className="text-sm" style={{ color: "#64748B" }}>
            Upload any CSV file to start analyzing. We'll automatically detect the schema and types.
          </p>
        </header>

        <section className="bg-white rounded-2xl shadow-sm border border-slate-200 p-1">
          <UploadZone onUploadComplete={() => router.push("/datasets")} />
        </section>

        <section className="grid md:grid-cols-2 gap-6">
          <div className="rounded-xl p-5 border border-slate-200 bg-white shadow-sm">
            <h3 className="text-sm font-bold mb-3 flex items-center gap-2" style={{ color: "#00296B" }}>
              <Database size={16} className="text-gold" /> Ingestion Rules
            </h3>
            <ul className="text-xs space-y-2" style={{ color: "#64748B" }}>
              <li>• Files must be in .csv format</li>
              <li>• Maximum recommended file size: 50MB</li>
              <li>• Column names are normalized to snake_case</li>
              <li>• Dates and numbers are auto-inferred</li>
            </ul>
          </div>
          <div className="rounded-xl p-5 border border-slate-200 bg-white shadow-sm">
            <h3 className="text-sm font-bold mb-3 flex items-center gap-2" style={{ color: "#00296B" }}>
              <Upload size={16} className="text-gold" /> Security & Privacy
            </h3>
            <p className="text-xs" style={{ color: "#64748B" }}>
              Your data is processed locally in temporary storage. No data is used for model training unless explicitly shared with the AI service for analysis.
            </p>
          </div>
        </section>
      </div>
    </div>
  );
}
