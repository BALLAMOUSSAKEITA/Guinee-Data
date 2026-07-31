import { redirect } from "next/navigation";
import Link from "next/link";
import { getCurrentUser } from "@/lib/api-server";

export default async function ProducteurLayout({ children }: { children: React.ReactNode }) {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion?redirect=/producteur/jeux");

  return (
    <div>
      <div className="border-b border-mist bg-ash">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-4 px-4 py-3 sm:px-6 lg:px-8">
          <span className="text-sm text-steel">Espace producteur</span>
          <nav className="flex gap-4 text-sm">
            <Link href="/producteur/jeux" className="text-steel hover:text-ember">
              Mes jeux de données
            </Link>
            <Link href="/producteur/jeux/nouveau" className="text-steel hover:text-ember">
              Nouveau jeu
            </Link>
          </nav>
        </div>
      </div>
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">{children}</div>
    </div>
  );
}
