"use client";

import Link from "next/link";
import { UserContributions } from "@/lib/stats";
import { Card, CardTitle } from "@/components/ui/Card";

const ACTION_LABELS: Record<string, string> = {
  updated: "Modification",
  submitted: "Soumission",
  approved: "Approbation",
  rejected: "Rejet",
  changes_requested: "Modifications demandées",
};

export function UserContributionsPanel({ data }: { data: UserContributions }) {
  const published = data.datasets.filter((d) => d.status === "published");

  return (
    <div className="mt-12 border-t border-mist pt-12">
      <h2 className="font-display text-2xl text-graphite">Mes contributions</h2>
      <p className="mt-1 text-sm text-steel">Impact de vos publications sur la plateforme</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-3">
        <Card>
          <p className="font-display text-2xl text-ember">{published.length}</p>
          <p className="text-sm text-steel">Jeux publiés</p>
        </Card>
        <Card>
          <p className="font-display text-2xl text-ember">{data.reuses_count}</p>
          <p className="text-sm text-steel">Réutilisations soumises</p>
        </Card>
        <Card>
          <p className="font-display text-2xl text-ember">
            {published.reduce((s, d) => s + d.download_count, 0)}
          </p>
          <p className="text-sm text-steel">Téléchargements cumulés</p>
        </Card>
      </div>

      {published.length > 0 && (
        <div className="mt-8">
          <CardTitle className="mb-4">Jeux publiés</CardTitle>
          <div className="space-y-2">
            {published.map((ds) => (
              <Link
                key={ds.slug}
                href={`/donnees/${ds.slug}`}
                className="flex items-center justify-between border border-mist p-3 hover:border-ember"
              >
                <div>
                  <p className="text-graphite">{ds.title}</p>
                  <p className="text-xs text-steel">{ds.organization_name}</p>
                </div>
                <div className="text-right text-xs text-steel">
                  <p>{ds.view_count} vues</p>
                  <p>{ds.download_count} téléchargements</p>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {data.recent_activity.length > 0 && (
        <div className="mt-8">
          <CardTitle className="mb-4">Activité récente</CardTitle>
          <div className="space-y-2">
            {data.recent_activity.map((a, i) => (
              <div key={i} className="border border-mist p-3 text-sm">
                <span className="text-ember">{ACTION_LABELS[a.action] ?? a.action}</span>
                {" — "}
                <Link href={`/producteur/jeux/${a.dataset_slug}/editer`} className="text-graphite hover:underline">
                  {a.dataset_title}
                </Link>
                <span className="ml-2 text-xs text-steel">
                  {new Date(a.created_at).toLocaleDateString("fr-FR")}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
