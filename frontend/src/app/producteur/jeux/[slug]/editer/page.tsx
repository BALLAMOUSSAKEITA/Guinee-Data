import { notFound } from "next/navigation";
import { fetchBackend } from "@/lib/api-server";
import { Dataset } from "@/lib/datasets";
import { DatasetEditForm } from "@/components/producteur/DatasetEditForm";

async function loadDataset(slug: string): Promise<Dataset | null> {
  try {
    return await fetchBackend<Dataset>(`/datasets/${slug}`);
  } catch {
    return null;
  }
}

export default async function EditerJeuPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const dataset = await loadDataset(slug);
  if (!dataset) notFound();
  return <DatasetEditForm dataset={dataset} />;
}
