import { redirect } from "next/navigation";
import { isAdmin } from "@/lib/auth";
import { getCurrentUser } from "@/lib/api-server";

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");
  if (!isAdmin(user)) redirect("/mon-compte");

  return (
    <div className="border-b border-mist bg-ash">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6 lg:px-8">
        <p className="text-sm text-steel">
          Administration — connecté en tant que{" "}
          <span className="text-graphite">{user.email}</span>
        </p>
        <nav className="flex gap-4 text-sm">
          <a href="/admin/utilisateurs" className="text-steel hover:text-ember">
            Utilisateurs
          </a>
          <a href="/admin/organisations" className="text-steel hover:text-ember">
            Organisations
          </a>
          <a href="/admin/validation" className="text-steel hover:text-ember">
            Validation
          </a>
          <a href="/admin/moderation" className="text-steel hover:text-ember">
            Modération
          </a>
          <a href="/admin/reutilisations" className="text-steel hover:text-ember">
            Réutilisations
          </a>
          <a href="/admin/audit" className="text-steel hover:text-ember">
            Audit
          </a>
          <a href="/admin/permissions" className="text-steel hover:text-ember">
            Permissions
          </a>
          <a href="/admin/thematiques" className="text-steel hover:text-ember">
            Thématiques
          </a>
          <a href="/admin/licences" className="text-steel hover:text-ember">
            Licences
          </a>
          <a href="/admin/parametres" className="text-steel hover:text-ember">
            Paramètres
          </a>
          <a href="/admin/api-usage" className="text-steel hover:text-ember">
            Usage API
          </a>
          <a href="/admin/analytics" className="text-steel hover:text-ember">
            Analytics
          </a>
          <a href="/admin/actualites" className="text-steel hover:text-ember">
            Actualités
          </a>
        </nav>
      </div>
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">{children}</div>
    </div>
  );
}
