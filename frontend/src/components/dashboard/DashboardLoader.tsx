"use client";

import React from "react";
import { motion } from "framer-motion";

export function DashboardSkeleton() {
  return (
    <div className="space-y-6 animate-pulse">
      {/* Header Skeleton */}
      <div className="h-20 bg-gray-200 rounded-xl w-full" />
      
      {/* Chart Skeleton */}
      <div className="h-64 bg-gray-200 rounded-xl w-full" />
      
      {/* Insights Skeleton */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="h-32 bg-gray-200 rounded-xl" />
        <div className="h-32 bg-gray-200 rounded-xl" />
      </div>
    </div>
  );
}

export function KPISkeleton() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      {[1, 2, 3, 4].map((i) => (
        <div key={i} className="h-24 bg-gray-200 rounded-xl" />
      ))}
    </div>
  );
}

export default function DashboardLoader() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="w-full max-w-6xl mx-auto p-4"
    >
      <KPISkeleton />
      <div className="mt-6">
        <DashboardSkeleton />
      </div>
    </motion.div>
  );
}
