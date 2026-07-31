import { Suspense } from "react";
import { DatasetList } from "@/lib/datasets";
import { CatalogFacets } from "@/lib/catalog";
import { DatasetCard } from "@/components/catalog/DatasetCard";
import { CatalogPagination, CatalogSidebar } from "@/components/catalog/CatalogFilters";
import { CatalogMap } from "@/components/catalog/CatalogMap";
import { SearchBar } from "@/components/catalog/SearchBar";
import { Badge } from "@/components/ui/Badge";

export const metadata = { title: "Catalogue des données" };

const PAGE_SIZE = 20;

async function fetchCatalog(params: URLSearchParams): Promise<DatasetList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  params.set("page_size", String(PAGE_SIZE));
  const response = await fetch(`${base}/catalog/datasets?${params}`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: PAGE_SIZE };
  return response.json();
}

async function fetchFacets(): Promise<CatalogFacets> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/catalog/facets`, { cache: "no-store" });
  if (!response.ok) return { themes: [], formats: [] };
  return response.json();
}

export default async function DonneesPage({
  searchParams,
}: {
  searchParams: Promise<{
    q?: string;
    theme?: string;
    format?: string;
    updated_since?: string;
    sort?: string;
    page?: string;
    bbox?: string;
  }>;
}) {
  const sp = await searchParams;
  const q = sp.q?.trim() ?? "";
  const page = Math.max(1, Number(sp.page) || 1);

  const apiParams = new URLSearchParams();
  if (q) apiParams.set("q", q);
  if (sp.theme) apiParams.set("theme", sp.theme);
  if (sp.format) apiParams.set("format", sp.format);
  if (sp.updated_since) apiParams.set("updated_since", sp.updated_since);
  if (sp.bbox) apiParams.set("bbox", sp.bbox);
  apiParams.set("sort", sp.sort ?? (q ? "relevance" : "updated_at"));
  apiParams.set("page", String(page));

  const [data, facets] = await Promise.all([fetchCatalog(apiParams), fetchFacets()]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="mb-8">
        <Badge variant="ember">Catalogue</Badge>
        <h1 className="mt-3 font-display text-4xl text-graphite">Jeux de données</h1>
        <p className="mt-2 text-steel">
          {data.total} jeu{data.total > 1 ? "x" : ""} de données publié{data.total > 1 ? "s" : ""}
        </p>
        <div className="mt-6 max-w-xl">
          <Suspense fallback={null}>
            <SearchBar initialQuery={q} autoRedirect={false} />
          </Suspense>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-4">
        <Suspense fallback={null}>
          <CatalogSidebar
            themes={facets.themes}
            formats={facets.formats}
            initialTheme={sp.theme ?? ""}
            initialFormat={sp.format ?? ""}
            initialUpdatedSince={sp.updated_since ?? ""}
            initialSort={sp.sort ?? (q ? "relevance" : "updated_at")}
            hasQuery={Boolean(q)}
          />
        </Suspense>

        <div className="lg:col-span-3">
          <Suspense fallback={null}>
            <CatalogMap />
          </Suspense>
          {data.items.length === 0 ? (
            <p className="text-steel">Aucun jeu de données ne correspond à votre recherche.</p>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2">
              {data.items.map((ds) => (
                <DatasetCard key={ds.id} dataset={ds} />
              ))}
            </div>
          )}
          <Suspense fallback={null}>
            <CatalogPagination page={page} total={data.total} pageSize={PAGE_SIZE} />
          </Suspense>
        </div>
      </div>
    </div>
  );
}
