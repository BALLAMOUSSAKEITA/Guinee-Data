import { AdminUsersPanel } from "@/components/admin/AdminUsersPanel";
import { AuthUser } from "@/lib/auth";
import { fetchBackend } from "@/lib/api-server";

export const metadata = {
  title: "Administration — Utilisateurs",
};

interface UserListResponse {
  items: AuthUser[];
  total: number;
  page: number;
  page_size: number;
}

export default async function AdminUsersPage() {
  const data = await fetchBackend<UserListResponse>("/admin/users");
  return <AdminUsersPanel initialData={data} />;
}
