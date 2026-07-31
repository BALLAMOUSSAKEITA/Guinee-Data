import { fetchBackend } from "@/lib/api-server";
import { ModerationQueue } from "@/lib/moderation";
import { AdminModerationPanel } from "@/components/admin/AdminModerationPanel";

export const metadata = { title: "Administration — Modération" };

export default async function AdminModerationPage() {
  const data = await fetchBackend<ModerationQueue>("/admin/moderation/queue");
  return <AdminModerationPanel initial={data} />;
}
