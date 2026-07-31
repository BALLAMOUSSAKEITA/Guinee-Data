import Link from "next/link";
import { Suspense } from "react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { SearchBar } from "@/components/catalog/SearchBar";
import { DatasetCard } from "@/components/catalog/DatasetCard";
import { CatalogFacets, CatalogStats } from "@/lib/catalog";
import { DatasetList } from "@/lib/datasets";

async function fetchStats(): Promise<CatalogStats> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/catalog/stats`, { cache: "no-store" });
  if (!response.ok) return { datasets: 0, organizations: 0, downloads: 0, views: 0 };
  return response.json();
}

async function fetchPlatformSettings(): Promise<{ platform_name: string; welcome_text: string }> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/admin/settings`, { next: { revalidate: 300 } });
  if (!response.ok) {
    return {
      platform_name: "Data Guinée",
      welcome_text:
        "Découvrez, téléchargez et réutilisez les données produites par les administrations guinéennes. Transparence, innovation et développement.",
    };
  }
  const data = await response.json();
  return { platform_name: data.platform_name, welcome_text: data.welcome_text };
}

async function fetchLatest(): Promise<DatasetList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/catalog/datasets?page_size=4&sort=updated_at`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 4 };
  return response.json();
}

async function fetchFacets(): Promise<CatalogFacets> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/catalog/facets`, { cache: "no-store" });
  if (!response.ok) return { themes: [], formats: [] };
  return response.json();
}

export default async function HomePage() {
  const [stats, latest, facets, platform] = await Promise.all([
    fetchStats(),
    fetchLatest(),
    fetchFacets(),
    fetchPlatformSettings(),
  ]);
  const topThemes = facets.themes.filter((t) => t.count > 0).slice(0, 6);

  return (
    <div>
      <section className="border-b border-mist bg-canvas px-4 py-20 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl">
          <Badge variant="ember" className="mb-6">République de Guinée</Badge>
          <h1 className="font-display text-4xl leading-tight text-graphite sm:text-5xl lg:text-6xl">
            {platform.platform_name === "Data Guinée" ? (
              <>
                La plateforme des{" "}
                <span className="text-ember">données publiques</span>
              </>
            ) : (
              <span className="text-ember">{platform.platform_name}</span>
            )}
          </h1>
          <p className="mt-6 max-w-2xl text-lg text-steel">
            {platform.welcome_text}
          </p>
          <div className="mt-10 flex max-w-xl flex-col gap-3 sm:flex-row">
            <Suspense fallback={null}>
              <SearchBar className="flex-1" autoRedirect={false} />
            </Suspense>
            <Link href="/donnees">
              <Button size="lg" className="w-full sm:w-auto">Explorer</Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="bg-ash px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-7xl gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: "Jeux de données", value: stats.datasets },
            { label: "Organisations", value: stats.organizations },
            { label: "Téléchargements", value: stats.downloads },
            { label: "Consultations", value: stats.views },
          ].map((stat) => (
            <Card key={stat.label}>
              <p className="font-display text-3xl text-ember">{stat.value.toLocaleString("fr-FR")}</p>
              <CardDescription className="mt-1">{stat.label}</CardDescription>
            </Card>
          ))}
        </div>
        <p className="mx-auto mt-6 max-w-7xl text-center">
          <Link href="/statistiques" className="text-sm text-ember hover:underline">
            Voir toutes les statistiques →
          </Link>
        </p>
      </section>

      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="mb-8 flex items-end justify-between gap-4">
            <div>
              <CardTitle className="text-2xl">Derniers jeux publiés</CardTitle>
              <CardDescription className="mt-1">Les données les plus récemment mises à disposition</CardDescription>
            </div>
            <Link href="/donnees" className="text-sm text-ember hover:underline">Voir tout →</Link>
          </div>
          {latest.items.length === 0 ? (
            <p className="text-steel">Aucun jeu publié pour le moment.</p>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
              {latest.items.map((ds) => (
                <DatasetCard key={ds.id} dataset={ds} />
              ))}
            </div>
          )}
        </div>
      </section>

      {topThemes.length > 0 && (
        <section className="border-t border-mist bg-ash px-4 py-16 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-7xl">
            <CardTitle className="text-2xl">Thématiques populaires</CardTitle>
            <div className="mt-6 flex flex-wrap gap-3">
              {topThemes.map((t) => (
                <Link
                  key={t.slug}
                  href={
                    t.slug === "sante"
                      ? "/sante"
                      : t.slug === "education"
                        ? "/education"
                        : t.slug === "economie"
                          ? "/economie"
                          : `/donnees/thematiques/${t.slug}`
                  }
                  className="border border-mist bg-canvas px-4 py-2 text-sm text-graphite hover:border-ember"
                >
                  {t.name} <span className="text-steel">({t.count})</span>
                </Link>
              ))}
            </div>
            <p className="mt-6 text-center">
              <Link href="/actualites" className="text-sm text-ember hover:underline">
                Lire les actualités open data →
              </Link>
            </p>
          </div>
        </section>
      )}
    </div>
  );
}
