import { fetchBackend } from "@/lib/api-server";
import { AuditLogList } from "@/lib/moderation";
import { AdminAuditPanel } from "@/components/admin/AdminAuditPanel";

export const metadata = { title: "Administration — Audit" };

export default async function AdminAuditPage() {
  const data = await fetchBackend<AuditLogList>("/admin/audit-logs");
  return <AdminAuditPanel initial={data} />;
}
