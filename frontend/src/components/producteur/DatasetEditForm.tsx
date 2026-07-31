"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Dataset, UPDATE_FREQUENCIES } from "@/lib/datasets";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { DatasetEditPanel } from "@/components/datasets/DatasetEditPanel";

interface AuditEntry {
  action: string;
  details: string | null;
  user_email: string | null;
  created_at: string;
}

export function DatasetEditForm({ dataset: initial }: { dataset: Dataset }) {
  const router = useRouter();
  const [dataset, setDataset] = useState(initial);
  const [form, setForm] = useState({
    title: initial.title,
    description: initial.description,
    keywords: initial.keywords.join(", "),
    update_frequency: initial.update_frequency ?? "monthly",
    scheduled_publish_at: initial.scheduled_publish_at
      ? new Date(initial.scheduled_publish_at).toISOString().slice(0, 16)
      : "",
  });
  const [audit, setAudit] = useState<AuditEntry[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch(`/api/datasets/${initial.slug}/audit`)
      .then((r) => r.json())
      .then(setAudit)
      .catch(() => {});
  }, [initial.slug]);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    const response = await fetch(`/api/datasets/${dataset.slug}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: form.title,
        description: form.description,
        keywords: form.keywords.split(",").map((k) => k.trim()).filter(Boolean),
        update_frequency: form.update_frequency,
        scheduled_publish_at: form.scheduled_publish_at
          ? new Date(form.scheduled_publish_at).toISOString()
          : null,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur");
      setLoading(false);
      return;
    }
    setDataset(data);
    router.refresh();
    setLoading(false);
  }

  return (
    <div>
      <Link href="/producteur/jeux" className="text-sm text-ember hover:underline">← Mes jeux</Link>
      <h1 className="mt-4 font-display text-3xl text-graphite">Éditer — {dataset.title}</h1>

      <Card className="mt-8">
        <CardTitle>Métadonnées</CardTitle>
        <form onSubmit={handleSave} className="mt-4 space-y-4">
          <Input label="Titre" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          <div>
            <label className="mb-1.5 block text-sm text-steel">Description</label>
            <textarea
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              rows={5}
              className="w-full border border-mist bg-canvas px-4 py-2.5"
            />
          </div>
          <Input label="Mots-clés" value={form.keywords} onChange={(e) => setForm({ ...form, keywords: e.target.value })} />
          <select
            value={form.update_frequency}
            onChange={(e) => setForm({ ...form, update_frequency: e.target.value })}
            className="w-full border border-mist bg-canvas px-4 py-2.5"
          >
            {UPDATE_FREQUENCIES.map((f) => (
              <option key={f.value} value={f.value}>{f.label}</option>
            ))}
          </select>
          <div>
            <label className="mb-1.5 block text-sm text-steel">Publication planifiée</label>
            <input
              type="datetime-local"
              value={form.scheduled_publish_at}
              onChange={(e) => setForm({ ...form, scheduled_publish_at: e.target.value })}
              className="w-full border border-mist bg-canvas px-4 py-2.5"
            />
            <p className="mt-1 text-xs text-steel">
              Le jeu sera publié automatiquement à la date choisie (± 5 min).
            </p>
          </div>
          {error && <p className="text-sm text-ember">{error}</p>}
          <Button type="submit" disabled={loading}>{loading ? "Enregistrement…" : "Enregistrer"}</Button>
        </form>
      </Card>

      <div className="mt-10">
        <DatasetEditPanel dataset={dataset} />
      </div>

      {audit.length > 0 && (
        <Card className="mt-10">
          <CardTitle>Historique</CardTitle>
          <ul className="mt-4 space-y-2 text-sm">
            {audit.map((a, i) => (
              <li key={i} className="border-b border-mist pb-2 text-steel">
                <span className="text-graphite">{a.action}</span> — {a.details ?? ""} · {a.user_email ?? "système"} · {new Date(a.created_at).toLocaleString("fr-FR")}
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
}
