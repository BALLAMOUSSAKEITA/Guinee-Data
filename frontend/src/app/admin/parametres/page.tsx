import { AdminSettingsForm } from "@/components/admin/AdminSettingsForm";
import { AdminStatsExportPanel } from "@/components/admin/AdminStatsExportPanel";

async function getSettings() {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/admin/settings`, { cache: "no-store" });
  if (!response.ok) {
    return {
      platform_name: "Data Guinée",
      welcome_text: "",
      support_email: "support@data.gouv.gn",
      logo_url: null,
      legal_notice: "",
      privacy_policy: "",
      max_upload_mb: 50,
      blocked_words: [],
      maintenance_mode: false,
      maintenance_message: "",
    };
  }
  return response.json();
}

export const metadata = { title: "Administration — Paramètres" };

export default async function AdminParametresPage() {
  const settings = await getSettings();
  return (
    <div>
      <AdminSettingsForm initial={settings} />
      <AdminStatsExportPanel />
    </div>
  );
}
