import Sidebar from "@/components/layout/Sidebar";

export const metadata = {
  title: "Dashboard | InsightFlow AI",
  description: "Conversational Business Intelligence Platform",
};

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen" style={{ backgroundColor: "#F8FAFB" }}>
      <Sidebar />
      <div className="flex-1 md:ml-[240px]">{children}</div>
    </div>
  );
}
