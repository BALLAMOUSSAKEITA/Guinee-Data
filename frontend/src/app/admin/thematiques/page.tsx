import { fetchBackend } from "@/lib/api-server";
import { Theme } from "@/lib/datasets";
import { AdminThemesPanel } from "@/components/admin/AdminThemesPanel";

export const metadata = { title: "Administration — Thématiques" };

export default async function AdminThemesPage() {
  const themes = await fetchBackend<Theme[]>("/admin/themes");
  return <AdminThemesPanel initialThemes={themes} />;
}
