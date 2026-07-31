"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useState } from "react";

export interface ThemeFacet {
  id: number;
  name: string;
  slug: string;
  count: number;
}

export interface FormatFacet {
  format: string;
  count: number;
}

interface CatalogSidebarProps {
  themes: ThemeFacet[];
  formats: FormatFacet[];
  initialTheme?: string;
  initialFormat?: string;
  initialUpdatedSince?: string;
  initialSort?: string;
  hasQuery?: boolean;
}

export function CatalogSidebar({
  themes,
  formats,
  initialTheme = "",
  initialFormat = "",
  initialUpdatedSince = "",
  initialSort = "updated_at",
  hasQuery = false,
}: CatalogSidebarProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [sort, setSort] = useState(initialSort);

  const navigate = useCallback(
    (updates: Record<string, string | null>) => {
      const params = new URLSearchParams(searchParams.toString());
      for (const [key, value] of Object.entries(updates)) {
        if (value) params.set(key, value);
        else params.delete(key);
      }
      params.delete("page");
      router.push(`/donnees?${params.toString()}`);
    },
    [router, searchParams],
  );

  return (
    <aside className="space-y-6" aria-label="Filtres du catalogue">
      <div>
        <h2 className="mb-3 text-sm font-medium text-graphite">Thématiques</h2>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => navigate({ theme: null })}
            className={`border px-3 py-1 text-sm ${!initialTheme ? "border-ember bg-ember/10 text-ember" : "border-mist text-steel"}`}
            aria-pressed={!initialTheme}
          >
            Toutes
          </button>
          {themes.filter((t) => t.count > 0).map((t) => (
            <button
              key={t.slug}
              type="button"
              onClick={() => navigate({ theme: t.slug })}
              className={`border px-3 py-1 text-sm ${initialTheme === t.slug ? "border-ember bg-ember/10 text-ember" : "border-mist text-steel"}`}
              aria-pressed={initialTheme === t.slug}
            >
              {t.name} ({t.count})
            </button>
          ))}
        </div>
      </div>

      <div>
        <label htmlFor="format-filter" className="mb-1.5 block text-sm text-steel">Format</label>
        <select
          id="format-filter"
          value={initialFormat}
          onChange={(e) => navigate({ format: e.target.value || null })}
          className="w-full border border-mist bg-canvas px-3 py-2 text-graphite"
        >
          <option value="">Tous</option>
          {formats.map((f) => (
            <option key={f.format} value={f.format}>{f.format.toUpperCase()} ({f.count})</option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="date-filter" className="mb-1.5 block text-sm text-steel">Mis à jour</label>
        <select
          id="date-filter"
          value={initialUpdatedSince}
          onChange={(e) => navigate({ updated_since: e.target.value || null })}
          className="w-full border border-mist bg-canvas px-3 py-2 text-graphite"
        >
          <option value="">Toutes dates</option>
          <option value="week">7 derniers jours</option>
          <option value="month">30 derniers jours</option>
          <option value="year">12 derniers mois</option>
        </select>
      </div>

      <div>
        <label htmlFor="sort-filter" className="mb-1.5 block text-sm text-steel">Tri</label>
        <select
          id="sort-filter"
          value={sort}
          onChange={(e) => {
            setSort(e.target.value);
            navigate({ sort: e.target.value });
          }}
          className="w-full border border-mist bg-canvas px-3 py-2 text-graphite"
        >
          <option value="updated_at">Plus récents</option>
          <option value="relevance" disabled={!hasQuery}>Pertinence</option>
        </select>
      </div>
    </aside>
  );
}

export function CatalogPagination({
  page,
  total,
  pageSize,
}: {
  page: number;
  total: number;
  pageSize: number;
}) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  function goTo(p: number) {
    const params = new URLSearchParams(searchParams.toString());
    if (p > 1) params.set("page", String(p));
    else params.delete("page");
    router.push(`/donnees?${params.toString()}`);
  }

  if (totalPages <= 1) return null;

  return (
    <div className="mt-8 flex items-center justify-between border-t border-mist pt-4">
      <p className="text-sm text-steel">
        Page {page} sur {totalPages} — {total} résultat{total > 1 ? "s" : ""}
      </p>
      <div className="flex gap-2">
        <button type="button" disabled={page <= 1} onClick={() => goTo(page - 1)} className="border border-mist px-3 py-1 text-sm disabled:opacity-40">
          Précédent
        </button>
        <button type="button" disabled={page >= totalPages} onClick={() => goTo(page + 1)} className="border border-mist px-3 py-1 text-sm disabled:opacity-40">
          Suivant
        </button>
      </div>
    </div>
  );
}
