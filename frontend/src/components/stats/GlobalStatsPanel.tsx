"use client";

import Link from "next/link";
import { GlobalStats } from "@/lib/stats";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

interface GlobalStatsPanelProps {
  data: GlobalStats;
}

function BarChart({
  items,
  labelKey,
  valueKey,
  maxBars = 12,
}: {
  items: Record<string, string | number>[];
  labelKey: string;
  valueKey: string;
  maxBars?: number;
}) {
  const slice = items.slice(-maxBars);
  const max = Math.max(...slice.map((i) => Number(i[valueKey])), 1);

  return (
    <div className="flex items-end gap-1 h-40">
      {slice.map((item, idx) => (
        <div key={idx} className="flex flex-1 flex-col items-center gap-1">
          <div
            className="w-full bg-ember/80"
            style={{
              height: `${(Number(item[valueKey]) / max) * 100}%`,
              minHeight: Number(item[valueKey]) ? 4 : 0,
            }}
            title={`${item[labelKey]}: ${item[valueKey]}`}
          />
          <span className="max-w-full truncate text-[9px] text-steel">
            {String(item[labelKey]).slice(5) || String(item[labelKey]).slice(0, 6)}
          </span>
        </div>
      ))}
    </div>
  );
}

export function GlobalStatsPanel({ data }: GlobalStatsPanelProps) {
  const maxTheme = Math.max(...data.themes_distribution.map((t) => t.count), 1);

  return (
    <div>
      <h1 className="font-display text-4xl text-graphite">Statistiques</h1>
      <p className="mt-2 text-steel">
        Indicateurs clés de l&apos;adoption de l&apos;open data en Guinée
      </p>

      <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {[
          { label: "Jeux de données", value: data.kpis.datasets },
          { label: "Organisations", value: data.kpis.organizations },
          { label: "Réutilisations", value: data.kpis.reuses },
          { label: "Téléchargements", value: data.kpis.downloads },
          { label: "Consultations", value: data.kpis.views },
          { label: "Visiteurs (estim.)", value: data.kpis.estimated_visitors },
        ].map((kpi) => (
          <Card key={kpi.label}>
            <p className="font-display text-2xl text-ember">{kpi.value.toLocaleString("fr-FR")}</p>
            <CardDescription className="mt-1">{kpi.label}</CardDescription>
          </Card>
        ))}
      </div>

      {data.publications_by_month.length > 0 && (
        <Card className="mt-10">
          <CardTitle>Publications par mois</CardTitle>
          <div className="mt-4">
            <BarChart
              items={data.publications_by_month}
              labelKey="month"
              valueKey="count"
            />
          </div>
        </Card>
      )}

      <div className="mt-10 grid gap-8 lg:grid-cols-2">
        <Card>
          <CardTitle>Top 10 jeux téléchargés</CardTitle>
          <div className="mt-4 space-y-3">
            {data.top_datasets.length === 0 ? (
              <p className="text-sm text-steel">Aucune donnée disponible.</p>
            ) : (
              data.top_datasets.map((ds, i) => (
                <Link
                  key={ds.slug}
                  href={`/donnees/${ds.slug}`}
                  className="flex items-center gap-3 hover:text-ember"
                >
                  <span className="w-6 text-sm text-steel">{i + 1}.</span>
                  <div className="flex-1">
                    <p className="text-sm text-graphite">{ds.title}</p>
                    <div className="mt-1 h-2 bg-ash">
                      <div
                        className="h-full bg-ember"
                        style={{
                          width: `${(ds.downloads / (data.top_datasets[0]?.downloads || 1)) * 100}%`,
                        }}
                      />
                    </div>
                  </div>
                  <span className="text-xs text-steel">{ds.downloads} dl</span>
                </Link>
              ))
            )}
          </div>
        </Card>

        <Card>
          <CardTitle>Répartition par thématique</CardTitle>
          <div className="mt-4 space-y-3">
            {data.themes_distribution.length === 0 ? (
              <p className="text-sm text-steel">Aucune thématique.</p>
            ) : (
              data.themes_distribution.map((t) => (
                <div key={t.slug}>
                  <div className="flex justify-between text-sm">
                    <span className="text-graphite">{t.name}</span>
                    <span className="text-steel">{t.count}</span>
                  </div>
                  <div className="mt-1 h-2 bg-ash">
                    <div
                      className="h-full bg-graphite/70"
                      style={{ width: `${(t.count / maxTheme) * 100}%` }}
                    />
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
