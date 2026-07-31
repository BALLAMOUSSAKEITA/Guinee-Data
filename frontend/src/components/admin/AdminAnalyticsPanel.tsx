"use client";

import { useEffect, useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";

interface AnalyticsData {
  period_days: number;
  top_searches: { query: string; count: number }[];
  top_searches_no_results: { query: string; count: number }[];
  funnel: { views: number; downloads: number; conversion_rate: number };
  download_heatmap: { theme: string; month: string; count: number }[];
  download_origins: { country_code: string; count: number }[];
}

export function AdminAnalyticsPanel() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/admin/analytics/advanced")
      .then((r) => r.json())
      .then((d) => {
        if (d.detail) setError(d.detail);
        else setData(d);
      })
      .catch(() => setError("Erreur de chargement"));
  }, []);

  if (error) return <p className="text-ember">{error}</p>;
  if (!data) return <p className="text-steel">Chargement…</p>;

  return (
    <div className="space-y-8">
      <Card>
        <CardTitle>Entonnoir vue → téléchargement ({data.period_days} jours)</CardTitle>
        <div className="mt-4 grid gap-4 sm:grid-cols-3">
          <div className="border border-mist p-4 text-center">
            <p className="text-3xl font-display text-graphite">{data.funnel.views}</p>
            <p className="text-sm text-steel">Vues</p>
          </div>
          <div className="border border-mist p-4 text-center">
            <p className="text-3xl font-display text-graphite">{data.funnel.downloads}</p>
            <p className="text-sm text-steel">Téléchargements</p>
          </div>
          <div className="border border-mist p-4 text-center">
            <p className="text-3xl font-display text-ember">{data.funnel.conversion_rate}%</p>
            <p className="text-sm text-steel">Conversion</p>
          </div>
        </div>
      </Card>

      <div className="grid gap-8 lg:grid-cols-2">
        <Card>
          <CardTitle>Top 10 recherches</CardTitle>
          <ul className="mt-4 space-y-2 text-sm">
            {data.top_searches.length === 0 ? (
              <li className="text-steel">Aucune donnée</li>
            ) : (
              data.top_searches.map((s) => (
                <li key={s.query} className="flex justify-between text-graphite">
                  <span>{s.query}</span>
                  <span className="text-steel">{s.count}</span>
                </li>
              ))
            )}
          </ul>
        </Card>

        <Card>
          <CardTitle>Recherches sans résultat</CardTitle>
          <ul className="mt-4 space-y-2 text-sm">
            {data.top_searches_no_results.length === 0 ? (
              <li className="text-steel">Aucune donnée</li>
            ) : (
              data.top_searches_no_results.map((s) => (
                <li key={s.query} className="flex justify-between text-graphite">
                  <span>{s.query}</span>
                  <span className="text-steel">{s.count}</span>
                </li>
              ))
            )}
          </ul>
        </Card>
      </div>

      <Card>
        <CardTitle>Heatmap téléchargements (thématique × mois)</CardTitle>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-mist text-left text-steel">
                <th className="p-2">Thématique</th>
                <th className="p-2">Mois</th>
                <th className="p-2">Téléchargements</th>
              </tr>
            </thead>
            <tbody>
              {data.download_heatmap.slice(0, 20).map((row, i) => (
                <tr key={i} className="border-b border-mist">
                  <td className="p-2 text-graphite">{row.theme}</td>
                  <td className="p-2 text-steel">{row.month}</td>
                  <td className="p-2 text-steel">{row.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Card>
        <CardTitle>Origine des téléchargements (anonymisé)</CardTitle>
        <ul className="mt-4 space-y-2 text-sm">
          {data.download_origins.length === 0 ? (
            <li className="text-steel">Données insuffisantes</li>
          ) : (
            data.download_origins.map((o) => (
              <li key={o.country_code} className="flex justify-between text-graphite">
                <span>{o.country_code ?? "Inconnu"}</span>
                <span className="text-steel">{o.count}</span>
              </li>
            ))
          )}
        </ul>
      </Card>
    </div>
  );
}
