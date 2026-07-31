"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ModerationQueue, REPORT_TYPE_LABELS } from "@/lib/moderation";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

export function AdminModerationPanel({ initial }: { initial: ModerationQueue }) {
  const router = useRouter();
  const [tab, setTab] = useState<"reports" | "comments" | "datasets" | "reuses">("reports");
  const [data, setData] = useState(initial);
  const [selectedReport, setSelectedReport] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");

  async function resolveReport(id: string, status: "resolved" | "rejected", hide = false) {
    setError("");
    const response = await fetch(`/api/admin/reports/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status, resolution_note: note || undefined, hide_content: hide }),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail ?? "Erreur");
      return;
    }
    setData((prev) => ({
      ...prev,
      reports: prev.reports.filter((r) => r.id !== id),
    }));
    setSelectedReport(null);
    setNote("");
    router.refresh();
  }

  async function moderateComment(id: string, action: "hide" | "delete") {
    const response = await fetch(`/api/admin/comments/${id}/moderate`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action }),
    });
    if (response.ok) {
      setData((prev) => ({
        ...prev,
        flagged_comments: prev.flagged_comments.filter((c) => c.id !== id),
      }));
      router.refresh();
    }
  }

  const tabs = [
    { id: "reports" as const, label: "Signalements", count: data.reports.length },
    { id: "comments" as const, label: "Commentaires", count: data.flagged_comments.length },
    { id: "datasets" as const, label: "Jeux en attente", count: data.pending_datasets.length },
    { id: "reuses" as const, label: "Réutilisations", count: data.pending_reuses.length },
  ];

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Centre de modération</h1>
      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      <div className="mt-6 flex flex-wrap gap-2 border-b border-mist">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setTab(t.id)}
            className={`px-4 py-2 text-sm ${tab === t.id ? "border-b-2 border-ember text-graphite" : "text-steel"}`}
          >
            {t.label} ({t.count})
          </button>
        ))}
      </div>

      <div className="mt-8">
        {tab === "reports" && (
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="space-y-3">
              {data.reports.length === 0 ? (
                <p className="text-steel">Aucun signalement ouvert.</p>
              ) : (
                data.reports.map((r) => (
                  <button
                    key={r.id}
                    type="button"
                    onClick={() => setSelectedReport(r.id)}
                    className={`w-full border p-4 text-left ${selectedReport === r.id ? "border-ember" : "border-mist"}`}
                  >
                    <div className="flex items-center gap-2">
                      <Badge variant="ember">{REPORT_TYPE_LABELS[r.report_type] ?? r.report_type}</Badge>
                      {r.auto_flagged && <Badge variant="outline">Auto-flag</Badge>}
                    </div>
                    <p className="mt-2 text-sm text-graphite">{r.description.slice(0, 120)}…</p>
                    <p className="mt-1 text-xs text-steel">
                      {r.target_type} · {r.reporter_email} · {new Date(r.created_at).toLocaleDateString("fr-FR")}
                    </p>
                  </button>
                ))
              )}
            </div>
            {selectedReport && (
              <Card>
                <CardTitle>Traiter le signalement</CardTitle>
                <Input label="Note de résolution" value={note} onChange={(e) => setNote(e.target.value)} className="mt-4" />
                <div className="mt-4 flex flex-wrap gap-2">
                  <Button onClick={() => resolveReport(selectedReport, "resolved")}>Résoudre</Button>
                  <Button variant="outline" onClick={() => resolveReport(selectedReport, "rejected")}>Rejeter</Button>
                  <Button variant="outline" onClick={() => resolveReport(selectedReport, "resolved", true)}>
                    Résoudre + masquer
                  </Button>
                </div>
              </Card>
            )}
          </div>
        )}

        {tab === "comments" && (
          <div className="space-y-3">
            {data.flagged_comments.map((c) => (
              <Card key={c.id}>
                <p className="text-sm text-graphite">{c.content}</p>
                <p className="mt-1 text-xs text-steel">{c.author_email}</p>
                <div className="mt-3 flex gap-2">
                  <Button size="sm" onClick={() => moderateComment(c.id, "hide")}>Masquer</Button>
                  <Button size="sm" variant="outline" onClick={() => moderateComment(c.id, "delete")}>Supprimer</Button>
                </div>
              </Card>
            ))}
          </div>
        )}

        {tab === "datasets" && (
          <div className="space-y-2">
            {data.pending_datasets.map((d) => (
              <Link key={d.slug} href="/admin/validation" className="block border border-mist p-3 hover:border-ember">
                {d.title}
              </Link>
            ))}
          </div>
        )}

        {tab === "reuses" && (
          <div className="space-y-2">
            {data.pending_reuses.map((r) => (
              <Link key={r.slug} href="/admin/reutilisations" className="block border border-mist p-3 hover:border-ember">
                {r.title}
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
