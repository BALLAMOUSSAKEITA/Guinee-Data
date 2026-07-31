import { GlobalStatsPanel } from "@/components/stats/GlobalStatsPanel";
import { GlobalStats } from "@/lib/stats";

export const metadata = { title: "Statistiques" };

async function getGlobalStats(): Promise<GlobalStats> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/stats/global`, { next: { revalidate: 300 } });
  if (!response.ok) {
    return {
      kpis: {
        datasets: 0,
        organizations: 0,
        reuses: 0,
        downloads: 0,
        views: 0,
        estimated_visitors: 0,
      },
      publications_by_month: [],
      top_datasets: [],
      themes_distribution: [],
    };
  }
  return response.json();
}

export default async function StatistiquesPage() {
  const data = await getGlobalStats();
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <GlobalStatsPanel data={data} />
    </div>
  );
}
