import { redirect } from "next/navigation";
import { isAdmin } from "@/lib/auth";
import { getCurrentUser } from "@/lib/api-server";

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");
  if (!isAdmin(user)) redirect("/mon-compte");

  return (
    <div className="border-b border-mist bg-ash">
      <div className="mx-auto max-w-7xl px-4 py-3 sm:px-6 lg:px-8">
        <p className="text-sm text-steel">
          Administration — connecté en tant que{" "}
          <span className="text-graphite">{user.email}</span>
        </p>
      </div>
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">{children}</div>
    </div>
  );
}
