import { notFound, redirect } from "next/navigation";
import { OrgStatsPanel } from "@/components/stats/OrgStatsPanel";
import { fetchBackend } from "@/lib/api-server";
import { OrgStats } from "@/lib/stats";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return { title: `Statistiques — ${slug}` };
}

export default async function OrganisationStatsPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;

  let data: OrgStats;
  try {
    data = await fetchBackend<OrgStats>(`/organizations/${slug}/stats`);
  } catch {
    redirect("/connexion");
  }

  if (!data) notFound();

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <OrgStatsPanel data={data} />
    </div>
  );
}
