"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Dataset, statusLabel } from "@/lib/datasets";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

interface AdminValidationPanelProps {
  initialData: { items: Dataset[]; total: number };
}

function daysSince(date: string | null | undefined): string {
  if (!date) return "—";
  const diff = Date.now() - new Date(date).getTime();
  return `${Math.floor(diff / 86400000)} j`;
}

export function AdminValidationPanel({ initialData }: AdminValidationPanelProps) {
  const router = useRouter();
  const [items, setItems] = useState(initialData.items);
  const [selected, setSelected] = useState<Dataset | null>(null);
  const [modal, setModal] = useState<"reject" | "changes" | null>(null);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");

  async function handleApprove(slug: string) {
    setError("");
    const response = await fetch(`/api/admin/datasets/${slug}/approve`, { method: "POST" });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      return;
    }
    setItems((prev) => prev.filter((d) => d.slug !== slug));
    setSelected(null);
    router.refresh();
  }

  async function handleAction(slug: string, action: "reject" | "request-changes") {
    if (reason.length < 10) {
      setError("Le motif doit contenir au moins 10 caractères");
      return;
    }
    setError("");
    const response = await fetch(`/api/admin/datasets/${slug}/${action}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(action === "reject" ? { reason } : { message: reason }),
    });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      return;
    }
    setItems((prev) => prev.filter((d) => d.slug !== slug));
    setSelected(null);
    setModal(null);
    setReason("");
    router.refresh();
  }

  return (
    <div className="grid gap-8 lg:grid-cols-2">
      <div>
        <h1 className="font-display text-3xl text-graphite">Validation</h1>
        <p className="mt-2 text-steel">{items.length} jeu(x) en attente</p>
        {error && <p className="mt-4 text-sm text-ember">{error}</p>}

        <div className="mt-8 space-y-3">
          {items.length === 0 ? (
            <p className="text-steel">Aucun jeu en attente.</p>
          ) : (
            items.map((ds) => (
              <button
                key={ds.id}
                type="button"
                onClick={() => setSelected(ds)}
                className={`w-full border p-4 text-left ${selected?.id === ds.id ? "border-ember" : "border-mist"}`}
              >
                <p className="font-medium text-graphite">{ds.title}</p>
                <p className="text-sm text-steel">{ds.organization_name} · en attente depuis {daysSince(ds.submitted_at)}</p>
              </button>
            ))
          )}
        </div>
      </div>

      {selected && (
        <Card>
          <CardTitle>{selected.title}</CardTitle>
          <CardDescription className="mt-2 line-clamp-4">{selected.description}</CardDescription>
          <div className="mt-4 flex flex-wrap gap-2">
            <Badge variant="ember">{statusLabel(selected.status)}</Badge>
            {selected.theme_names.map((t) => (
              <Badge key={t} variant="outline">{t}</Badge>
            ))}
          </div>
          <p className="mt-4 text-sm text-steel">{selected.resources.length} ressource(s)</p>
          <ul className="mt-2 text-sm text-slate">
            {selected.resources.map((r) => (
              <li key={r.id}>{r.title} ({r.format})</li>
            ))}
          </ul>

          {modal ? (
            <div className="mt-6 space-y-2">
              <Input label="Motif (min. 10 car.)" value={reason} onChange={(e) => setReason(e.target.value)} />
              <div className="flex gap-2">
                <Button size="sm" onClick={() => handleAction(selected.slug, modal === "reject" ? "reject" : "request-changes")}>
                  Confirmer
                </Button>
                <Button size="sm" variant="outline" onClick={() => setModal(null)}>Annuler</Button>
              </div>
            </div>
          ) : (
            <div className="mt-6 flex flex-wrap gap-2">
              <Button size="sm" onClick={() => handleApprove(selected.slug)}>Approuver</Button>
              <Button size="sm" variant="outline" onClick={() => setModal("reject")}>Rejeter</Button>
              <Button size="sm" variant="outline" onClick={() => setModal("changes")}>Demander modifications</Button>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}
