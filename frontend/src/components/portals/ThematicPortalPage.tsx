import Link from "next/link";
import { Suspense } from "react";
import { DatasetCard } from "@/components/catalog/DatasetCard";
import { CatalogPagination } from "@/components/catalog/CatalogFilters";
import { DatasetList } from "@/lib/datasets";
import { Badge } from "@/components/ui/Badge";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const PAGE_SIZE = 12;

export interface ThematicPortalConfig {
  themeSlug: string;
  title: string;
  description: string;
  accentClass: string;
  editorial: string;
}

async function fetchThemeDatasets(theme: string, page: number): Promise<DatasetList> {
  const params = new URLSearchParams({ theme, page_size: String(PAGE_SIZE), page: String(page) });
  const response = await fetch(`${API_URL}/catalog/datasets?${params}`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: PAGE_SIZE };
  return response.json();
}

export async function ThematicPortalPage({
  config,
  page = 1,
}: {
  config: ThematicPortalConfig;
  page?: number;
}) {
  const data = await fetchThemeDatasets(config.themeSlug, page);

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className={`border-l-4 pl-6 ${config.accentClass}`}>
        <Badge variant="ember">Plateforme thématique</Badge>
        <h1 className="mt-3 font-display text-4xl text-graphite">{config.title}</h1>
        <p className="mt-3 max-w-3xl text-lg text-steel">{config.description}</p>
      </div>

      <div className="mt-10 border border-mist bg-ash p-6">
        <p className="text-steel leading-relaxed">{config.editorial}</p>
        <Link href={`/donnees?theme=${config.themeSlug}`} className="mt-4 inline-block text-sm text-ember hover:underline">
          Voir tous les jeux {config.title.toLowerCase()} →
        </Link>
      </div>

      <p className="mt-10 text-steel">
        {data.total} jeu{data.total > 1 ? "x" : ""} de données
      </p>

      {data.items.length === 0 ? (
        <p className="mt-6 text-steel">Aucun jeu publié dans cette thématique.</p>
      ) : (
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {data.items.map((ds) => (
            <DatasetCard key={ds.id} dataset={ds} />
          ))}
        </div>
      )}

      <Suspense fallback={null}>
        <CatalogPagination page={page} total={data.total} pageSize={PAGE_SIZE} />
      </Suspense>
    </div>
  );
}

export const THEMATIC_PORTALS: Record<string, ThematicPortalConfig> = {
  sante: {
    themeSlug: "sante",
    title: "Open Data Santé",
    description: "Données publiques du secteur de la santé en Guinée.",
    accentClass: "border-ember",
    editorial:
      "Indicateurs sanitaires, couverture vaccinale, infrastructures hospitalières et statistiques démographiques pour éclairer les politiques de santé publique.",
  },
  education: {
    themeSlug: "education",
    title: "Open Data Éducation",
    description: "Données ouvertes sur l'éducation et la formation en Guinée.",
    accentClass: "border-[#c9a227]",
    editorial:
      "Effectifs scolaires, résultats aux examens, infrastructures éducatives et programmes de formation — des ressources pour les chercheurs et décideurs.",
  },
  economie: {
    themeSlug: "economie",
    title: "Open Data Économie",
    description: "Indicateurs économiques et financiers de la Guinée.",
    accentClass: "border-[#1a5f4a]",
    editorial:
      "Commerce, budget, emploi et statistiques macroéconomiques pour accompagner l'innovation et la transparence budgétaire.",
  },
};
