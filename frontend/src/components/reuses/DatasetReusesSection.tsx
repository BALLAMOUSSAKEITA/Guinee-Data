import Link from "next/link";
import { Reuse } from "@/lib/reuses";
import { ReuseCard } from "@/components/reuses/ReuseCard";
import { CardTitle } from "@/components/ui/Card";

export function DatasetReusesSection({ reuses }: { reuses: Reuse[] }) {
  if (reuses.length === 0) return null;

  return (
    <div className="mt-10">
      <CardTitle className="text-xl">Réutilisations associées</CardTitle>
      <p className="mt-1 text-sm text-steel">
        Applications et visualisations créées à partir de ce jeu de données
      </p>
      <div className="mt-6 grid gap-6 sm:grid-cols-2">
        {reuses.map((r) => (
          <ReuseCard key={r.id} reuse={r} />
        ))}
      </div>
      <Link href="/reutilisations" className="mt-4 inline-block text-sm text-ember hover:underline">
        Voir toutes les réutilisations →
      </Link>
    </div>
  );
}
