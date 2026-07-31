"use client";

import { useState } from "react";
import { Dataset } from "@/lib/datasets";
import { Reuse } from "@/lib/reuses";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { ResourceTable } from "@/components/catalog/ResourceTable";
import { ResourceVersionTimeline } from "@/components/catalog/ResourceVersionTimeline";
import { ViewTracker } from "@/components/catalog/ViewTracker";
import { DatasetReusesSection } from "@/components/reuses/DatasetReusesSection";
import { DatasetApiTab } from "@/components/catalog/DatasetApiTab";
import { ReportModal } from "@/components/community/ReportModal";
import { SubscribeButton } from "@/components/subscriptions/SubscribeButton";
import { AuthUser } from "@/lib/auth";
import { CommentList } from "@/lib/community";
import { UPDATE_FREQUENCIES } from "@/lib/datasets";
import Link from "next/link";

interface DatasetDetailProps {
  dataset: Dataset;
  reuses?: Reuse[];
  user?: AuthUser | null;
  initialComments?: CommentList;
}

function freqLabel(value: string | null): string {
  return UPDATE_FREQUENCIES.find((f) => f.value === value)?.label ?? value ?? "—";
}

export function DatasetDetail({ dataset, reuses = [], user = null, initialComments }: DatasetDetailProps) {
  const [tab, setTab] = useState<"resources" | "schema" | "dictionary" | "discussions" | "api">("resources");
  const schema = dataset.schema as { columns?: { name: string; type: string }[] } | null;
  const dictionary = (dataset.data_dictionary ?? []) as {
    field: string;
    description: string;
    type: string;
    example: string;
  }[];

  return (
    <div>
      <ViewTracker slug={dataset.slug} />

      <nav className="mb-6 text-sm text-steel" aria-label="Fil d'Ariane">
        <Link href="/" className="hover:text-ember">Accueil</Link>
        {" / "}
        <Link href="/donnees" className="hover:text-ember">Données</Link>
        {" / "}
        <span className="text-graphite">{dataset.title}</span>
      </nav>

      <h1 className="font-display text-4xl text-graphite">{dataset.title}</h1>
      <p className="mt-2 text-sm text-slate">
        {dataset.view_count ?? 0} vues · {dataset.download_count ?? 0} téléchargements
      </p>

      <div className="mt-4 flex flex-wrap items-center gap-4">
        <div className="flex flex-wrap gap-2">
          {dataset.theme_names.map((t) => (
            <Badge key={t} variant="ember">{t}</Badge>
          ))}
          {dataset.license_name && <Badge variant="outline">{dataset.license_name}</Badge>}
          {dataset.quality_badge && (
            <Badge variant="ember" title={`Score qualité : ${dataset.quality_score ?? "—"}/100`}>
              ★ Données de qualité
            </Badge>
          )}
        </div>
        <SubscribeButton targetType="dataset" targetId={dataset.id} loggedIn={Boolean(user)} />
        <ReportModal targetType="dataset" targetId={dataset.id} />
      </div>

      {dataset.organization_slug && (
        <p className="mt-4 text-steel">
          Producteur :{" "}
          <Link href={`/organisations/${dataset.organization_slug}`} className="text-ember hover:underline">
            {dataset.organization_name}
          </Link>
        </p>
      )}

      <Card className="mt-8">
        <CardTitle>Description</CardTitle>
        <CardDescription className="mt-3 text-base leading-relaxed text-steel">
          {dataset.description}
        </CardDescription>
      </Card>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4 text-sm">
        <div><span className="text-steel">Créé le</span><p className="text-graphite">{new Date(dataset.created_at).toLocaleDateString("fr-FR")}</p></div>
        <div><span className="text-steel">Mis à jour</span><p className="text-graphite">{new Date(dataset.updated_at).toLocaleDateString("fr-FR")}</p></div>
        <div><span className="text-steel">Fréquence MAJ</span><p className="text-graphite">{freqLabel(dataset.update_frequency)}</p></div>
        <div><span className="text-steel">Couverture</span><p className="text-graphite">
          {[dataset.temporal_coverage_start, dataset.temporal_coverage_end].filter(Boolean).join(" → ") || "—"}
        </p></div>
      </div>

      {dataset.keywords.length > 0 && (
        <div className="mt-6 flex flex-wrap gap-2">
          {dataset.keywords.map((k) => (
            <Badge key={k} variant="outline">{k}</Badge>
          ))}
        </div>
      )}

      <div className="mt-10 border-b border-mist">
        <div className="flex gap-4">
          {(["resources", "schema", "dictionary", "api", "discussions"] as const).map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setTab(t)}
              className={`border-b-2 px-2 pb-3 text-sm ${tab === t ? "border-ember text-graphite" : "border-transparent text-steel"}`}
            >
              {t === "resources" ? "Ressources" : t === "schema" ? "Schéma" : t === "dictionary" ? "Dictionnaire" : t === "api" ? "API" : "Discussions"}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-6">
        {tab === "resources" && (
          <>
            <ResourceTable slug={dataset.slug} resources={dataset.resources} />
            <ResourceVersionTimeline slug={dataset.slug} resources={dataset.resources} />
          </>
        )}
        {tab === "schema" && (
          schema?.columns?.length ? (
            <table className="w-full text-sm">
              <thead><tr className="bg-ash text-steel"><th className="p-2 text-left">Colonne</th><th className="p-2 text-left">Type</th></tr></thead>
              <tbody>
                {schema.columns.map((c) => (
                  <tr key={c.name} className="border-b border-mist"><td className="p-2">{c.name}</td><td className="p-2">{c.type}</td></tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="text-steel">Schéma non renseigné.</p>
          )
        )}
        {tab === "dictionary" && (
          dictionary.length ? (
            <table className="w-full text-sm">
              <thead><tr className="bg-ash text-steel"><th className="p-2 text-left">Champ</th><th className="p-2 text-left">Type</th><th className="p-2 text-left">Description</th><th className="p-2 text-left">Exemple</th></tr></thead>
              <tbody>
                {dictionary.map((d) => (
                  <tr key={d.field} className="border-b border-mist">
                    <td className="p-2">{d.field}</td><td className="p-2">{d.type}</td><td className="p-2">{d.description || "—"}</td><td className="p-2">{d.example || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="text-steel">Dictionnaire non renseigné.</p>
          )
        )}
        {tab === "api" && <DatasetApiTab dataset={dataset} />}
        {tab === "discussions" && (
          <CommentsSection
            targetType="dataset"
            slug={dataset.slug}
            user={user}
            initialData={initialComments}
            sortable
            showSolution
          />
        )}
      </div>

      <DatasetReusesSection reuses={reuses} />
    </div>
  );
}
