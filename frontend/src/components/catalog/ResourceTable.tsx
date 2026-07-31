"use client";

import { useState } from "react";
import { formatBytes } from "@/lib/datasets";
import { Resource } from "@/lib/datasets";
import { Button } from "@/components/ui/Button";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface ResourceTableProps {
  slug: string;
  resources: Resource[];
}

export function ResourceTable({ slug, resources }: ResourceTableProps) {
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [preview, setPreview] = useState<{ headers: string[]; rows: string[][] } | null>(null);
  const [previewError, setPreviewError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handlePreview(resourceId: string, format: string) {
    if (!["csv", "json", "geojson"].includes(format)) {
      setPreviewError(`Aperçu non disponible pour ${format.toUpperCase()}`);
      setPreviewId(resourceId);
      setPreview(null);
      return;
    }
    setLoading(true);
    setPreviewError("");
    setPreviewId(resourceId);
    const response = await fetch(`/api/datasets/${slug}/resources/${resourceId}/preview`);
    const data = await response.json();
    if (!response.ok) {
      setPreviewError(data.detail ?? "Erreur");
      setPreview(null);
    } else if (data.type === "table") {
      setPreview({ headers: data.headers, rows: data.rows });
    } else {
      setPreviewError("Aperçu tabulaire non disponible pour ce format");
      setPreview(null);
    }
    setLoading(false);
  }

  return (
    <div>
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-mist bg-ash text-left text-steel">
              <th className="p-3">Nom</th>
              <th className="p-3">Format</th>
              <th className="p-3">Taille</th>
              <th className="p-3">Date</th>
              <th className="p-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            {resources.map((r) => (
              <tr key={r.id} className="border-b border-mist">
                <td className="p-3 text-graphite">{r.title}</td>
                <td className="p-3 uppercase text-steel">{r.format}</td>
                <td className="p-3 text-steel">{formatBytes(r.size_bytes)}</td>
                <td className="p-3 text-steel">
                  {new Date(r.created_at).toLocaleDateString("fr-FR")}
                </td>
                <td className="p-3">
                  <div className="flex flex-wrap gap-2">
                    <a
                      href={`${API_URL}/datasets/${slug}/resources/${r.id}/download`}
                      className="inline-block"
                    >
                      <Button size="sm">Télécharger</Button>
                    </a>
                    <Button size="sm" variant="outline" onClick={() => handlePreview(r.id, r.format)}>
                      Aperçu
                    </Button>
                  </div>
                  {r.versions && r.versions.length > 1 && (
                    <div className="mt-2 space-y-1 text-xs text-slate">
                      {r.versions.map((v) => (
                        <div key={v.id}>
                          v{v.version_number} —{" "}
                          <a
                            href={`${API_URL}/datasets/${slug}/resources/${r.id}/download?version_id=${v.id}`}
                            className="text-ember hover:underline"
                          >
                            Télécharger
                          </a>
                        </div>
                      ))}
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {previewId && (
        <div className="mt-6 border border-mist p-4">
          <h3 className="mb-3 font-medium text-graphite">Aperçu des données</h3>
          {loading && <p className="text-steel">Chargement…</p>}
          {previewError && <p className="text-sm text-ember">{previewError}</p>}
          {preview && (
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="bg-ash">
                    {preview.headers.map((h) => (
                      <th key={h} className="border border-mist p-2 text-left">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.rows.map((row, i) => (
                    <tr key={i}>
                      {row.map((cell, j) => (
                        <td key={j} className="border border-mist p-2">{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
