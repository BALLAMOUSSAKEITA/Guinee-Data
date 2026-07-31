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

export function AdminValidationPanel({ initialData }: AdminValidationPanelProps) {
  const router = useRouter();
  const [items, setItems] = useState(initialData.items);
  const [rejectSlug, setRejectSlug] = useState<string | null>(null);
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
    router.refresh();
  }

  async function handleReject(slug: string) {
    if (reason.length < 10) {
      setError("Le motif doit contenir au moins 10 caractères");
      return;
    }
    setError("");
    const response = await fetch(`/api/admin/datasets/${slug}/reject`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reason }),
    });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      return;
    }
    setItems((prev) => prev.filter((d) => d.slug !== slug));
    setRejectSlug(null);
    setReason("");
    router.refresh();
  }

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Validation des jeux de données</h1>
      <p className="mt-2 text-steel">{items.length} jeu(x) en attente</p>

      {error && <p className="mt-4 text-sm text-ember">{error}</p>}

      <div className="mt-8 space-y-4">
        {items.length === 0 ? (
          <p className="text-steel">Aucun jeu en attente de validation.</p>
        ) : (
          items.map((ds) => (
            <Card key={ds.id}>
              <CardTitle>{ds.title}</CardTitle>
              <CardDescription className="mt-1">
                {ds.organization_name} · {ds.resources.length} ressource(s)
              </CardDescription>
              <div className="mt-3 flex flex-wrap gap-2">
                <Badge variant="ember">{statusLabel(ds.status)}</Badge>
                {ds.theme_names.map((t) => (
                  <Badge key={t} variant="outline">{t}</Badge>
                ))}
              </div>

              {rejectSlug === ds.slug ? (
                <div className="mt-4 space-y-2">
                  <Input label="Motif de rejet" value={reason} onChange={(e) => setReason(e.target.value)} />
                  <div className="flex gap-2">
                    <Button size="sm" onClick={() => handleReject(ds.slug)}>Confirmer le rejet</Button>
                    <Button size="sm" variant="outline" onClick={() => setRejectSlug(null)}>Annuler</Button>
                  </div>
                </div>
              ) : (
                <div className="mt-4 flex gap-2">
                  <Button size="sm" onClick={() => handleApprove(ds.slug)}>Approuver</Button>
                  <Button size="sm" variant="outline" onClick={() => setRejectSlug(ds.slug)}>Rejeter</Button>
                </div>
              )}
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
