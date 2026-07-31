"use client";

import { useState } from "react";
import { REPORT_TYPES, ReportTargetType, ReportType } from "@/lib/community";
import { Button } from "@/components/ui/Button";

interface ReportModalProps {
  targetType: ReportTargetType;
  targetId: string;
  label?: string;
}

export function ReportModal({ targetType, targetId, label = "Signaler un problème" }: ReportModalProps) {
  const [open, setOpen] = useState(false);
  const [reportType, setReportType] = useState<ReportType>("qualite_donnees");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const response = await fetch("/api/reports", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          report_type: reportType,
          target_type: targetType,
          target_id: targetId,
          description,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(typeof data.detail === "string" ? data.detail : "Erreur");
        return;
      }
      setSuccess(true);
      setDescription("");
    } finally {
      setLoading(false);
    }
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="text-sm text-steel hover:text-ember"
      >
        {label}
      </button>
    );
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-graphite/40 p-4">
      <div className="w-full max-w-md border border-mist bg-canvas p-6">
        <h2 className="font-display text-xl text-graphite">Signaler un problème</h2>
        {success ? (
          <div className="mt-4">
            <p className="text-sm text-steel">Merci, votre signalement a été enregistré.</p>
            <Button className="mt-4" onClick={() => { setOpen(false); setSuccess(false); }}>
              Fermer
            </Button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div>
              <label className="mb-1.5 block text-sm text-steel">Type</label>
              <select
                value={reportType}
                onChange={(e) => setReportType(e.target.value as ReportType)}
                className="w-full border border-mist bg-canvas px-4 py-2.5 text-sm"
              >
                {REPORT_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-sm text-steel">Description</label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows={4}
                required
                minLength={10}
                className="w-full border border-mist bg-canvas px-4 py-2.5 text-sm"
                placeholder="Décrivez le problème…"
              />
            </div>
            {error && <p className="text-sm text-red-600">{error}</p>}
            <div className="flex gap-3">
              <Button type="submit" disabled={loading}>{loading ? "Envoi…" : "Envoyer"}</Button>
              <Button type="button" variant="outline" onClick={() => setOpen(false)}>Annuler</Button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
