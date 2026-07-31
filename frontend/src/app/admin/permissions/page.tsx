import { fetchBackend } from "@/lib/api-server";
import { PermissionsMatrix } from "@/lib/moderation";
import { AdminPermissionsPanel } from "@/components/admin/AdminPermissionsPanel";

export const metadata = { title: "Administration — Permissions" };

export default async function AdminPermissionsPage() {
  const matrix = await fetchBackend<PermissionsMatrix>("/admin/permissions/matrix");
  return <AdminPermissionsPanel matrix={matrix} />;
}
