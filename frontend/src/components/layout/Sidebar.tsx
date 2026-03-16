"use client";

import React from "react";
import Link from "next/link";
import {
  LayoutDashboard,
  MessageSquare,
  Upload,
  Database,
  Settings,
  BarChart3,
  Sparkles,
} from "lucide-react";

const nav = [
  { label: "Dashboard", icon: LayoutDashboard, href: "/dashboard" },
  { label: "Chat", icon: MessageSquare, href: "/chat" },
  { label: "Upload Data", icon: Upload, href: "/upload" },
  { label: "Datasets", icon: Database, href: "/datasets" },
  { label: "Analytics", icon: BarChart3, href: "/analytics" },
];

export default function Sidebar() {
  return (
    <aside
      className="hidden md:flex flex-col w-[240px] min-h-screen fixed top-0 left-0 z-40"
      style={{ backgroundColor: "#00296B" }}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-6 border-b" style={{ borderColor: "#003F88" }}>
        <div
          className="w-9 h-9 rounded-lg flex items-center justify-center"
          style={{ backgroundColor: "#FDC500" }}
        >
          <Sparkles size={20} style={{ color: "#00296B" }} />
        </div>
        <div>
          <p className="text-sm font-bold tracking-wide" style={{ color: "#FDC500" }}>
            InsightFlow
          </p>
          <p className="text-[10px] tracking-widest uppercase" style={{ color: "#64748B" }}>
            AI Platform
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {nav.map((item) => (
          <Link
            key={item.label}
            href={item.href}
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors group"
            style={{ color: "#B0C4DE" }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = "#003F88";
              e.currentTarget.style.color = "#FDC500";
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = "transparent";
              e.currentTarget.style.color = "#B0C4DE";
            }}
          >
            <item.icon size={18} />
            {item.label}
          </Link>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-3 py-4 border-t" style={{ borderColor: "#003F88" }}>
        <Link
          href="#"
          className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors"
          style={{ color: "#64748B" }}
        >
          <Settings size={18} />
          Settings
        </Link>
        <p className="text-[10px] px-3 mt-2" style={{ color: "#4A6FA5" }}>
          v1.0.0 · Powered by Gemini
        </p>
      </div>
    </aside>
  );
}
