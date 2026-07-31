"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { Reuse, REUSE_TYPES, ReuseList } from "@/lib/reuses";
import { ReuseCard } from "@/components/reuses/ReuseCard";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

interface ReuseGalleryProps {
  initialData: ReuseList;
}

export function ReuseGallery({ initialData }: ReuseGalleryProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [q, setQ] = useState(searchParams.get("q") ?? "");
  const [type, setType] = useState(searchParams.get("type") ?? "");
  const [sort, setSort] = useState(searchParams.get("sort") ?? "recent");

  function applyFilters(e?: React.FormEvent) {
    e?.preventDefault();
    const params = new URLSearchParams();
    if (q.trim()) params.set("q", q.trim());
    if (type) params.set("type", type);
    if (sort && sort !== "recent") params.set("sort", sort);
    router.push(`/reutilisations?${params.toString()}`);
  }

  const totalPages = Math.ceil(initialData.total / initialData.page_size);

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-4xl text-graphite">Réutilisations</h1>
          <p className="mt-2 text-steel">
            Applications, visualisations et analyses créées à partir des données publiques
          </p>
        </div>
        <Button onClick={() => router.push("/reutilisations/nouvelle")}>
          Soumettre une réutilisation
        </Button>
      </div>

      <form onSubmit={applyFilters} className="mt-8 flex flex-wrap gap-4">
        <Input
          label="Recherche"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Titre, description…"
          className="min-w-[200px] flex-1"
        />
        <div>
          <label className="mb-1.5 block text-sm text-steel">Type</label>
          <select
            value={type}
            onChange={(e) => setType(e.target.value)}
            className="border border-mist bg-canvas px-4 py-2.5 text-sm"
          >
            <option value="">Tous</option>
            {REUSE_TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="mb-1.5 block text-sm text-steel">Tri</label>
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="border border-mist bg-canvas px-4 py-2.5 text-sm"
          >
            <option value="recent">Plus récentes</option>
            <option value="popular">Plus populaires</option>
          </select>
        </div>
        <Button type="submit" className="self-end">Filtrer</Button>
      </form>

      <p className="mt-6 text-sm text-steel">{initialData.total} réutilisation(s)</p>

      {initialData.items.length === 0 ? (
        <p className="mt-8 text-steel">Aucune réutilisation publiée pour le moment.</p>
      ) : (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {initialData.items.map((reuse: Reuse) => (
            <ReuseCard key={reuse.id} reuse={reuse} />
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <div className="mt-8 flex justify-center gap-2">
          {Array.from({ length: totalPages }, (_, i) => i + 1).slice(0, 10).map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => {
                const params = new URLSearchParams(searchParams.toString());
                params.set("page", String(p));
                router.push(`/reutilisations?${params.toString()}`);
              }}
              className={`px-3 py-1 text-sm ${p === initialData.page ? "bg-ember text-canvas" : "border border-mist text-graphite"}`}
            >
              {p}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
