import { fetchBackend } from "@/lib/api-server";
import { ReuseList } from "@/lib/reuses";
import { AdminReusesPanel } from "@/components/admin/AdminReusesPanel";

export const metadata = { title: "Administration — Réutilisations" };

export default async function AdminReutilisationsPage() {
  const data = await fetchBackend<ReuseList>("/admin/reuses");
  return <AdminReusesPanel initialItems={data.items} />;
}
