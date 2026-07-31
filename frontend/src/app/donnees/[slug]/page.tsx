import { notFound } from "next/navigation";
import type { Metadata } from "next";
import { DatasetDetail } from "@/components/catalog/DatasetDetail";
import { Dataset } from "@/lib/datasets";
import { Reuse } from "@/lib/reuses";
import { CommentList } from "@/lib/community";
import { getCurrentUser } from "@/lib/api-server";

async function getPublishedDataset(slug: string): Promise<Dataset | null> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/datasets/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  const data = await response.json();
  if (data.status !== "published") return null;
  return data;
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const dataset = await getPublishedDataset(slug);
  if (!dataset) return { title: "Jeu de données introuvable" };

  return {
    title: dataset.title,
    description: dataset.description.slice(0, 160),
    openGraph: {
      title: dataset.title,
      description: dataset.description.slice(0, 160),
      type: "website",
      siteName: "Data Guinée",
    },
    twitter: {
      card: "summary_large_image",
      title: dataset.title,
      description: dataset.description.slice(0, 160),
    },
  };
}

async function getDatasetReuses(slug: string): Promise<Reuse[]> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/datasets/${slug}/reuses`, { cache: "no-store" });
  if (!response.ok) return [];
  return response.json();
}

async function getDatasetComments(slug: string): Promise<CommentList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/datasets/${slug}/comments`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 20 };
  return response.json();
}

export default async function DatasetDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const [dataset, reuses, user, comments] = await Promise.all([
    getPublishedDataset(slug),
    getDatasetReuses(slug),
    getCurrentUser(),
    getDatasetComments(slug),
  ]);
  if (!dataset) notFound();

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
      <DatasetDetail dataset={dataset} reuses={reuses} user={user} initialComments={comments} />
    </div>
  );
}
