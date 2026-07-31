import { Suspense } from "react";
import { ReuseGallery } from "@/components/reuses/ReuseGallery";
import { ReuseList } from "@/lib/reuses";

export const metadata = { title: "Réutilisations" };

async function fetchReuses(searchParams: {
  q?: string;
  type?: string;
  sort?: string;
  page?: string;
}): Promise<ReuseList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const params = new URLSearchParams();
  if (searchParams.q) params.set("q", searchParams.q);
  if (searchParams.type) params.set("type", searchParams.type);
  if (searchParams.sort) params.set("sort", searchParams.sort);
  if (searchParams.page) params.set("page", searchParams.page);
  const response = await fetch(`${base}/reuses?${params.toString()}`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 20 };
  return response.json();
}

export default async function ReutilisationsPage({
  searchParams,
}: {
  searchParams: Promise<{ q?: string; type?: string; sort?: string; page?: string }>;
}) {
  const sp = await searchParams;
  const data = await fetchReuses(sp);

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <Suspense fallback={null}>
        <ReuseGallery initialData={data} />
      </Suspense>
    </div>
  );
}
