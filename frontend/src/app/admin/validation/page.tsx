import { AdminValidationPanel } from "@/components/admin/AdminValidationPanel";
import { fetchBackend } from "@/lib/api-server";
import { DatasetList } from "@/lib/datasets";

export const metadata = { title: "Administration — Validation" };

export default async function AdminValidationPage() {
  const data = await fetchBackend<DatasetList>("/admin/datasets");
  return <AdminValidationPanel initialData={data} />;
}
