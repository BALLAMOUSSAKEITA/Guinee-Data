"use client";

import Link from "next/link";
import { ProducerDashboard } from "@/lib/producer";

interface ProducerDashboardPanelProps {
  data: ProducerDashboard;
}

export function ProducerDashboardPanel({ data }: ProducerDashboardPanelProps) {
  const maxChart = Math.max(...data.downloads_chart.map((p) => p.count), 1);

  return (
    <div>
      <h1 className="font-display text-4xl text-graphite">Tableau de bord</h1>
      <p className="mt-2 text-steel">Vue d&apos;ensemble de vos publications</p>

      <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {[
          { label: "Publiés", value: data.stats.published },
          { label: "En attente", value: data.stats.pending },
          { label: "Brouillons", value: data.stats.draft },
          { label: "Vues", value: data.stats.total_views },
          { label: "Téléchargements", value: data.stats.total_downloads },
        ].map((s) => (
          <div key={s.label} className="border border-mist bg-ash p-4">
            <p className="font-display text-2xl text-ember">{s.value}</p>
            <p className="text-sm text-steel">{s.label}</p>
          </div>
        ))}
      </div>

      <div className="mt-8 flex flex-wrap gap-3">
        <Link href="/producteur/jeux/nouveau" className="border border-ember bg-ember px-4 py-2 text-sm text-canvas">
          Publier un jeu
        </Link>
        <Link href="/producteur/jeux?status=draft" className="border border-mist px-4 py-2 text-sm text-graphite">
          Voir les brouillons
        </Link>
      </div>

      {data.downloads_chart.length > 0 && (
        <div className="mt-10 border border-mist p-4">
          <h2 className="mb-4 text-sm font-medium text-graphite">Téléchargements (30 jours)</h2>
          <div className="flex items-end gap-1 h-32">
            {data.downloads_chart.map((p) => (
              <div key={p.date} className="flex-1 flex flex-col items-center gap-1">
                <div
                  className="w-full bg-ember/80"
                  style={{ height: `${(p.count / maxChart) * 100}%`, minHeight: p.count ? 4 : 0 }}
                  title={`${p.date}: ${p.count}`}
                />
                <span className="text-[10px] text-slate rotate-45 origin-left">{p.date.slice(5)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="mt-10">
        <h2 className="mb-4 text-lg text-graphite">Dernières modifications</h2>
        <div className="space-y-3">
          {data.recent_datasets.map((ds) => (
            <Link key={ds.id} href={`/producteur/jeux/${ds.slug}/editer`} className="block border border-mist p-3 hover:border-ember">
              <p className="text-graphite">{ds.title}</p>
              <p className="text-xs text-steel">{ds.status} · {new Date(ds.updated_at).toLocaleDateString("fr-FR")}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
