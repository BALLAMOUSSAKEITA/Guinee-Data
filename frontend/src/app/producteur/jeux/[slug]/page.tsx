import { notFound } from "next/navigation";
import { fetchBackend } from "@/lib/api-server";
import { Dataset } from "@/lib/datasets";
import { DatasetEditPanel } from "@/components/datasets/DatasetEditPanel";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return { title: `Éditer — ${slug}` };
}

async function loadDataset(slug: string): Promise<Dataset | null> {
  try {
    return await fetchBackend<Dataset>(`/datasets/${slug}`);
  } catch {
    return null;
  }
}

export default async function EditJeuPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const dataset = await loadDataset(slug);
  if (!dataset) notFound();
  return <DatasetEditPanel dataset={dataset} />;
}
