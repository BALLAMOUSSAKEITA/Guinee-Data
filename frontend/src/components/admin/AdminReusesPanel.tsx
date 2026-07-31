"use client";

import Link from "next/link";
import { Reuse, reuseStatusLabel, reuseTypeLabel } from "@/lib/reuses";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { useRouter } from "next/navigation";
import { useState } from "react";

export function AdminReusesPanel({ initialItems }: { initialItems: Reuse[] }) {
  const router = useRouter();
  const [items, setItems] = useState(initialItems);
  const [selected, setSelected] = useState<Reuse | null>(null);
  const [reason, setReason] = useState("");
  const [showReject, setShowReject] = useState(false);
  const [error, setError] = useState("");

  async function handleApprove(slug: string) {
    setError("");
    const response = await fetch(`/api/admin/reuses/${slug}/approve`, { method: "POST" });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      return;
    }
    setItems((prev) => prev.filter((r) => r.slug !== slug));
    setSelected(null);
    router.refresh();
  }

  async function handleReject(slug: string) {
    if (reason.length < 10) {
      setError("Le motif doit contenir au moins 10 caractères");
      return;
    }
    setError("");
    const response = await fetch(`/api/admin/reuses/${slug}/reject`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reason }),
    });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      return;
    }
    setItems((prev) => prev.filter((r) => r.slug !== slug));
    setSelected(null);
    setShowReject(false);
    setReason("");
    router.refresh();
  }

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Modération réutilisations</h1>
      <p className="mt-2 text-steel">{items.length} en attente de validation</p>
      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <div className="space-y-3">
          {items.map((r) => (
            <button
              key={r.id}
              type="button"
              onClick={() => { setSelected(r); setShowReject(false); }}
              className={`w-full border p-4 text-left ${selected?.id === r.id ? "border-ember" : "border-mist"}`}
            >
              <p className="text-graphite">{r.title}</p>
              <p className="text-xs text-steel">
                {reuseTypeLabel(r.reuse_type)} · {reuseStatusLabel(r.status)}
              </p>
            </button>
          ))}
        </div>

        {selected && (
          <Card>
            <CardTitle>{selected.title}</CardTitle>
            <p className="mt-3 text-sm text-steel">{selected.description}</p>
            <p className="mt-2 text-sm">
              <a href={selected.url} target="_blank" rel="noopener noreferrer" className="text-ember hover:underline">
                {selected.url}
              </a>
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {selected.datasets.map((d) => (
                <Link key={d.id} href={`/donnees/${d.slug}`}>
                  <Badge variant="outline">{d.title}</Badge>
                </Link>
              ))}
            </div>
            {!showReject ? (
              <div className="mt-6 flex gap-3">
                <Button onClick={() => handleApprove(selected.slug)}>Approuver</Button>
                <Button variant="outline" onClick={() => setShowReject(true)}>Rejeter</Button>
              </div>
            ) : (
              <div className="mt-6 space-y-3">
                <Input label="Motif du rejet" value={reason} onChange={(e) => setReason(e.target.value)} />
                <div className="flex gap-3">
                  <Button onClick={() => handleReject(selected.slug)}>Confirmer le rejet</Button>
                  <Button variant="outline" onClick={() => setShowReject(false)}>Annuler</Button>
                </div>
              </div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
}
