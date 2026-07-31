"use client";

import { useEffect, useState } from "react";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { ApiUsageStats } from "@/lib/api-usage";

export function AdminApiUsagePanel() {
  const [stats, setStats] = useState<ApiUsageStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/admin/api-usage?days=7")
      .then((r) => r.json())
      .then((data) => setStats(data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="h-40 animate-pulse bg-ash" />;
  }

  if (!stats || stats.total_requests === undefined) {
    return <Card className="p-6 text-steel">Impossible de charger les statistiques API.</Card>;
  }

  return (
    <div>
      <p className="mb-6 text-sm text-steel">
        Statistiques des requêtes sur <code>/api/v1/*</code> — {stats.period_days} derniers jours.
      </p>

      <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="p-4">
          <CardDescription>Total requêtes</CardDescription>
          <p className="mt-1 font-display text-3xl text-graphite">{stats.total_requests}</p>
        </Card>
        <Card className="p-4">
          <CardDescription>Erreurs 4xx</CardDescription>
          <p className="mt-1 font-display text-3xl text-amber-700">{stats.errors_4xx}</p>
        </Card>
        <Card className="p-4">
          <CardDescription>Erreurs 5xx</CardDescription>
          <p className="mt-1 font-display text-3xl text-red-700">{stats.errors_5xx}</p>
        </Card>
        <Card className="p-4">
          <CardDescription>Latence p95</CardDescription>
          <p className="mt-1 font-display text-3xl text-graphite">{stats.latency_p95_ms} ms</p>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <CardTitle>Top endpoints</CardTitle>
          {stats.top_endpoints.length === 0 ? (
            <p className="mt-4 text-sm text-steel">Aucune requête enregistrée.</p>
          ) : (
            <table className="mt-4 w-full text-sm">
              <thead>
                <tr className="border-b border-mist text-left text-steel">
                  <th className="pb-2">Endpoint</th>
                  <th className="pb-2 text-right">Requêtes</th>
                </tr>
              </thead>
              <tbody>
                {stats.top_endpoints.map((row) => (
                  <tr key={row.path} className="border-b border-mist/50">
                    <td className="py-2 font-mono text-xs text-graphite">{row.path}</td>
                    <td className="py-2 text-right text-steel">{row.count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>

        <Card className="p-6">
          <CardTitle>Requêtes par jour</CardTitle>
          {stats.daily_requests.length === 0 ? (
            <p className="mt-4 text-sm text-steel">Aucune donnée.</p>
          ) : (
            <ul className="mt-4 space-y-2">
              {stats.daily_requests.map((day) => (
                <li key={day.date} className="flex justify-between text-sm">
                  <span className="text-steel">{day.date}</span>
                  <span className="font-medium text-graphite">{day.count}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  );
}
