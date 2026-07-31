import { Suspense } from "react";
import Link from "next/link";
import { DatasetList } from "@/lib/datasets";
import { DatasetCard } from "@/components/catalog/DatasetCard";
import { SearchBar } from "@/components/catalog/SearchBar";
import { Badge } from "@/components/ui/Badge";

async function fetchThemeCatalog(slug: string, page = 1): Promise<DatasetList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const params = new URLSearchParams({ theme: slug, page: String(page), page_size: "20" });
  const response = await fetch(`${base}/catalog/datasets?${params}`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 20 };
  return response.json();
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return { title: `Thématique — ${slug}` };
}

export default async function ThematiquePage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<{ page?: string }>;
}) {
  const { slug } = await params;
  const sp = await searchParams;
  const page = Math.max(1, Number(sp.page) || 1);
  const data = await fetchThemeCatalog(slug, page);

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <Link href="/donnees" className="text-sm text-ember hover:underline">← Catalogue</Link>
      <Badge variant="ember" className="mt-4">Thématique</Badge>
      <h1 className="mt-3 font-display text-4xl capitalize text-graphite">{slug.replace(/-/g, " ")}</h1>
      <p className="mt-2 text-steel">{data.total} jeu{data.total > 1 ? "x" : ""} de données</p>

      <div className="mt-6 max-w-xl">
        <Suspense fallback={null}>
          <SearchBar autoRedirect={false} />
        </Suspense>
      </div>

      <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {data.items.map((ds) => (
          <DatasetCard key={ds.id} dataset={ds} />
        ))}
      </div>
    </div>
  );
}
