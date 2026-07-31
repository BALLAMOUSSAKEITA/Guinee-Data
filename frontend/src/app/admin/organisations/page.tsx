import { AdminOrganizationsPanel } from "@/components/admin/AdminOrganizationsPanel";
import { fetchBackend } from "@/lib/api-server";
import { OrganizationList } from "@/lib/organizations";

export const metadata = {
  title: "Administration — Organisations",
};

export default async function AdminOrganizationsPage() {
  const data = await fetchBackend<OrganizationList>("/admin/organizations?page_size=100");
  return <AdminOrganizationsPanel initialData={data} />;
}
