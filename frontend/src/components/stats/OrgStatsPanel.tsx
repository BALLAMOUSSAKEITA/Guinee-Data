"use client";

import Link from "next/link";
import { OrgStats } from "@/lib/stats";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

function ChangeBadge({ value }: { value: number | null }) {
  if (value === null) return <span className="text-xs text-steel">—</span>;
  const positive = value >= 0;
  return (
    <span className={`text-xs ${positive ? "text-ember" : "text-red-600"}`}>
      {positive ? "+" : ""}
      {value}% vs mois préc.
    </span>
  );
}

export function OrgStatsPanel({ data }: { data: OrgStats }) {
  const maxChart = Math.max(...data.downloads_chart.map((p) => p.count), 1);

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">{data.organization_name}</h1>
      <p className="mt-2 text-steel">Statistiques de performance</p>

      <div className="mt-8 grid gap-4 sm:grid-cols-3">
        <Card>
          <p className="font-display text-2xl text-ember">{data.metrics.published}</p>
          <CardDescription>Jeux publiés</CardDescription>
          <ChangeBadge value={data.metrics.published_change_pct} />
        </Card>
        <Card>
          <p className="font-display text-2xl text-ember">{data.metrics.total_views.toLocaleString("fr-FR")}</p>
          <CardDescription>Vues totales</CardDescription>
          <ChangeBadge value={data.metrics.views_change_pct} />
        </Card>
        <Card>
          <p className="font-display text-2xl text-ember">{data.metrics.total_downloads.toLocaleString("fr-FR")}</p>
          <CardDescription>Téléchargements</CardDescription>
          <ChangeBadge value={data.metrics.downloads_change_pct} />
        </Card>
      </div>

      {data.popular_dataset && (
        <Card className="mt-8">
          <CardTitle>Jeu le plus populaire</CardTitle>
          <Link href={`/donnees/${data.popular_dataset.slug}`} className="mt-2 block text-ember hover:underline">
            {data.popular_dataset.title}
          </Link>
          <p className="mt-1 text-sm text-steel">
            {data.popular_dataset.downloads} téléchargements · {data.popular_dataset.views} vues
          </p>
        </Card>
      )}

      {data.downloads_chart.length > 0 && (
        <Card className="mt-8">
          <CardTitle>Téléchargements (30 jours)</CardTitle>
          <div className="mt-4 flex h-32 items-end gap-1">
            {data.downloads_chart.map((p) => (
              <div key={p.date} className="flex flex-1 flex-col items-center gap-1">
                <div
                  className="w-full bg-ember/80"
                  style={{ height: `${(p.count / maxChart) * 100}%`, minHeight: p.count ? 4 : 0 }}
                />
                <span className="text-[10px] text-steel">{p.date.slice(5)}</span>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
