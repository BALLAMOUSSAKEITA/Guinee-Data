"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Dataset, formatBytes, statusLabel } from "@/lib/datasets";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

interface DatasetEditPanelProps {
  dataset: Dataset;
}

export function DatasetEditPanel({ dataset: initial }: DatasetEditPanelProps) {
  const router = useRouter();
  const [dataset, setDataset] = useState(initial);
  const [error, setError] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [fileTitle, setFileTitle] = useState("");
  const [urlForm, setUrlForm] = useState({ title: "", url: "", format: "csv" });

  async function handleAddFile() {
    if (!file) return;
    setError("");
    const form = new FormData();
    form.append("file", file);
    form.append("title", fileTitle || file.name);
    const response = await fetch(`/api/datasets/${dataset.slug}/resources/file`, { method: "POST", body: form });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur upload");
      return;
    }
    setDataset((d) => ({ ...d, resources: [...d.resources, data] }));
    setFile(null);
    setFileTitle("");
    router.refresh();
  }

  async function handleAddUrl() {
    setError("");
    const response = await fetch(`/api/datasets/${dataset.slug}/resources/url`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(urlForm),
    });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur URL");
      return;
    }
    setDataset((d) => ({ ...d, resources: [...d.resources, data] }));
    setUrlForm({ title: "", url: "", format: "csv" });
    router.refresh();
  }

  async function handleSubmit() {
    setError("");
    const response = await fetch(`/api/datasets/${dataset.slug}/submit`, { method: "POST" });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur soumission");
      return;
    }
    setDataset(data);
    router.refresh();
  }

  return (
    <div>
      <Link href="/producteur/jeux" className="text-sm text-ember hover:underline">
        ← Mes jeux de données
      </Link>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <h1 className="font-display text-3xl text-graphite">{dataset.title}</h1>
        <Badge variant="ember">{statusLabel(dataset.status)}</Badge>
      </div>
      <p className="mt-2 text-steel">{dataset.organization_name}</p>
      {dataset.rejection_reason && (
        <p className="mt-2 text-sm text-ember">Motif de rejet : {dataset.rejection_reason}</p>
      )}

      {(dataset.status === "draft" || dataset.status === "rejected") && (
        <Button className="mt-4" onClick={handleSubmit}>
          Soumettre pour validation
        </Button>
      )}

      <Card className="mt-8">
        <CardTitle>Ressources ({dataset.resources.length})</CardTitle>
        <div className="mt-4 space-y-2">
          {dataset.resources.map((r) => (
            <div key={r.id} className="border border-mist p-3 text-sm">
              <div className="flex justify-between">
                <div>
                  <p className="text-graphite">{r.title}</p>
                  <p className="text-slate">{r.format.toUpperCase()} · {r.resource_type}</p>
                </div>
                <div className="text-right text-slate">
                  {formatBytes(r.size_bytes)}
                  {r.checksum && <p className="text-xs">SHA-256: {r.checksum.slice(0, 12)}…</p>}
                </div>
              </div>
              {r.versions && r.versions.length > 0 && (
                <div className="mt-2 border-t border-mist pt-2 text-xs text-slate">
                  {r.versions.map((v) => (
                    <p key={v.id}>v{v.version_number} — {v.changelog ?? "—"} ({new Date(v.created_at).toLocaleDateString("fr-FR")})</p>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </Card>

      <Card variant="ash" className="mt-6">
        <CardTitle>Ajouter un fichier</CardTitle>
        <input type="file" className="mt-3" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        <Input label="Titre" value={fileTitle} onChange={(e) => setFileTitle(e.target.value)} className="mt-2" />
        <Button className="mt-3" onClick={handleAddFile} disabled={!file}>
          Uploader
        </Button>
      </Card>

      <Card variant="ash" className="mt-6">
        <CardTitle>Ajouter une URL</CardTitle>
        <Input label="Titre" value={urlForm.title} onChange={(e) => setUrlForm({ ...urlForm, title: e.target.value })} />
        <Input label="URL" type="url" value={urlForm.url} onChange={(e) => setUrlForm({ ...urlForm, url: e.target.value })} className="mt-2" />
        <Button className="mt-3" onClick={handleAddUrl}>
          Ajouter
        </Button>
      </Card>

      {error && <p className="mt-4 text-sm text-ember">{error}</p>}
    </div>
  );
}
