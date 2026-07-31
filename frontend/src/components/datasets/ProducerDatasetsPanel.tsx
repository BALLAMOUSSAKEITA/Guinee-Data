"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Dataset, statusLabel } from "@/lib/datasets";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

interface ProducerDatasetsPanelProps {
  initialData: { items: Dataset[]; total: number };
}

export function ProducerDatasetsPanel({ initialData }: ProducerDatasetsPanelProps) {
  const router = useRouter();
  const [items, setItems] = useState(initialData.items);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(false);

  async function reload(status?: string) {
    setLoading(true);
    const params = new URLSearchParams({ scope: "mine", page_size: "50" });
    if (status) params.set("status", status);
    const response = await fetch(`/api/datasets?${params}`);
    if (response.ok) {
      const data = await response.json();
      setItems(data.items);
    }
    setLoading(false);
  }

  async function handleArchive(slug: string, title: string) {
    if (!confirm(`Archiver « ${title} » ?`)) return;
    const response = await fetch(`/api/datasets/${slug}`, { method: "DELETE" });
    if (response.ok) {
      await reload(statusFilter || undefined);
      router.refresh();
    }
  }

  return (
    <div>
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-4xl text-graphite">Mes jeux de données</h1>
          <p className="mt-2 text-steel">{initialData.total} jeu(x) de données</p>
        </div>
        <Link href="/producteur/jeux/nouveau">
          <Button>Nouveau jeu</Button>
        </Link>
      </div>

      <div className="mb-6">
        <select
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            reload(e.target.value || undefined);
          }}
          className="border border-mist bg-canvas px-4 py-2.5 text-graphite"
        >
          <option value="">Tous les statuts</option>
          <option value="draft">Brouillon</option>
          <option value="pending">En attente</option>
          <option value="published">Publié</option>
          <option value="rejected">Rejeté</option>
          <option value="archived">Archivé</option>
        </select>
      </div>

      {loading ? (
        <p className="text-steel">Chargement…</p>
      ) : items.length === 0 ? (
        <p className="text-steel">Aucun jeu de données. Commencez par en créer un.</p>
      ) : (
        <div className="space-y-4">
          {items.map((ds) => (
            <Card key={ds.id}>
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <CardTitle>{ds.title}</CardTitle>
                  <CardDescription className="mt-1">
                    {ds.organization_name} · {ds.resources.length} ressource(s) · modifié le{" "}
                    {new Date(ds.updated_at).toLocaleDateString("fr-FR")}
                  </CardDescription>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <Badge variant="ember">{statusLabel(ds.status)}</Badge>
                    {ds.theme_names.map((t) => (
                      <Badge key={t} variant="outline">
                        {t}
                      </Badge>
                    ))}
                  </div>
                </div>
                <div className="flex gap-2">
                  <Link href={`/producteur/jeux/${ds.slug}`}>
                    <Button variant="outline" size="sm">
                      Éditer
                    </Button>
                  </Link>
                  {ds.status !== "archived" && (
                    <Button variant="ghost" size="sm" onClick={() => handleArchive(ds.slug, ds.title)}>
                      Archiver
                    </Button>
                  )}
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
