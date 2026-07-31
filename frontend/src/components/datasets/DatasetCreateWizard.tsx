"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { License, Theme, UPDATE_FREQUENCIES } from "@/lib/datasets";
import { Organization } from "@/lib/organizations";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

interface DatasetCreateWizardProps {
  themes: Theme[];
  licenses: License[];
  organizations: Organization[];
}

export function DatasetCreateWizard({ themes, licenses, organizations }: DatasetCreateWizardProps) {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [slug, setSlug] = useState("");
  const [form, setForm] = useState({
    title: "",
    description: "",
    keywords: "",
    license_id: licenses[0]?.id ?? 0,
    organization_id: organizations[0]?.id ?? "",
    theme_ids: [] as number[],
    temporal_coverage_start: "",
    temporal_coverage_end: "",
    update_frequency: "monthly",
  });
  const [file, setFile] = useState<File | null>(null);
  const [fileTitle, setFileTitle] = useState("");
  const [urlForm, setUrlForm] = useState({ title: "", url: "", format: "csv" });

  function toggleTheme(id: number) {
    setForm((prev) => ({
      ...prev,
      theme_ids: prev.theme_ids.includes(id)
        ? prev.theme_ids.filter((t) => t !== id)
        : [...prev.theme_ids, id],
    }));
  }

  async function createDraft() {
    setError("");
    if (form.description.length < 100) {
      setError("La description doit contenir au moins 100 caractères");
      return false;
    }
    if (form.theme_ids.length === 0) {
      setError("Sélectionnez au moins une thématique");
      return false;
    }

    const response = await fetch("/api/datasets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: form.title,
        description: form.description,
        keywords: form.keywords.split(",").map((k) => k.trim()).filter(Boolean),
        license_id: form.license_id,
        organization_id: form.organization_id,
        theme_ids: form.theme_ids,
        temporal_coverage_start: form.temporal_coverage_start || null,
        temporal_coverage_end: form.temporal_coverage_end || null,
        update_frequency: form.update_frequency,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      setError(typeof data.detail === "string" ? data.detail : "Erreur de création");
      return false;
    }

    setSlug(data.slug);
    return true;
  }

  async function uploadResources(currentSlug: string) {
    if (file) {
      const uploadForm = new FormData();
      uploadForm.append("file", file);
      uploadForm.append("title", fileTitle || file.name);
      const fileRes = await fetch(`/api/datasets/${currentSlug}/resources/file`, {
        method: "POST",
        body: uploadForm,
      });
      if (!fileRes.ok) {
        const data = await fileRes.json();
        throw new Error(data.detail ?? "Erreur upload fichier");
      }
    }

    if (urlForm.url && urlForm.title) {
      const urlRes = await fetch(`/api/datasets/${currentSlug}/resources/url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(urlForm),
      });
      if (!urlRes.ok) {
        const data = await urlRes.json();
        throw new Error(data.detail ?? "Erreur ajout URL");
      }
    }
  }

  async function handleNext() {
    setLoading(true);
    try {
      if (step === 1) {
        setStep(2);
      } else if (step === 2) {
        const ok = await createDraft();
        if (ok) setStep(3);
      } else if (step === 3) {
        if (!file && !urlForm.url) {
          setError("Ajoutez au moins un fichier ou une URL");
          setLoading(false);
          return;
        }
        await uploadResources(slug);
        router.push(`/producteur/jeux/${slug}`);
        router.refresh();
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Erreur");
    } finally {
      setLoading(false);
    }
  }

  if (organizations.length === 0) {
    return (
      <Card>
        <CardTitle>Organisation requise</CardTitle>
        <CardDescription className="mt-2">
          Vous devez être membre d&apos;une organisation pour publier des données.
        </CardDescription>
      </Card>
    );
  }

  return (
    <Card className="mx-auto max-w-3xl">
      <CardTitle>Nouveau jeu de données</CardTitle>
      <CardDescription className="mt-2">Étape {step} sur 3</CardDescription>

      {step === 1 && (
        <div className="mt-6 space-y-4">
          <Input label="Titre" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          <div>
            <label className="mb-1.5 block text-sm text-steel">Description (min. 100 caractères)</label>
            <textarea
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              rows={5}
              className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
            />
            <p className="mt-1 text-xs text-slate">{form.description.length} / 100</p>
          </div>
          <Input
            label="Mots-clés (séparés par des virgules)"
            value={form.keywords}
            onChange={(e) => setForm({ ...form, keywords: e.target.value })}
            placeholder="santé, vaccination, 2024"
            required
          />
          <div>
            <label className="mb-1.5 block text-sm text-steel">Organisation</label>
            <select
              value={form.organization_id}
              onChange={(e) => setForm({ ...form, organization_id: e.target.value })}
              className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
            >
              {organizations.map((o) => (
                <option key={o.id} value={o.id}>{o.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="mb-1.5 block text-sm text-steel">Licence</label>
            <select
              value={form.license_id}
              onChange={(e) => setForm({ ...form, license_id: Number(e.target.value) })}
              className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
            >
              {licenses.map((l) => (
                <option key={l.id} value={l.id}>{l.name}</option>
              ))}
            </select>
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="mt-6 space-y-4">
          <div>
            <label className="mb-2 block text-sm text-steel">Thématiques</label>
            <div className="flex flex-wrap gap-2">
              {themes.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => toggleTheme(t.id)}
                  className={`border px-3 py-1 text-sm ${form.theme_ids.includes(t.id) ? "border-ember bg-ember/10 text-ember" : "border-mist text-steel"}`}
                >
                  {t.name}
                </button>
              ))}
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input label="Couverture début" type="date" value={form.temporal_coverage_start} onChange={(e) => setForm({ ...form, temporal_coverage_start: e.target.value })} />
            <Input label="Couverture fin" type="date" value={form.temporal_coverage_end} onChange={(e) => setForm({ ...form, temporal_coverage_end: e.target.value })} />
          </div>
          <div>
            <label className="mb-1.5 block text-sm text-steel">Fréquence de mise à jour</label>
            <select
              value={form.update_frequency}
              onChange={(e) => setForm({ ...form, update_frequency: e.target.value })}
              className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
            >
              {UPDATE_FREQUENCIES.map((f) => (
                <option key={f.value} value={f.value}>{f.label}</option>
              ))}
            </select>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="mt-6 space-y-6">
          <div>
            <label className="mb-1.5 block text-sm text-steel">Fichier (CSV, JSON, XLSX, PDF, GeoJSON, ZIP)</label>
            <input type="file" accept=".csv,.json,.xlsx,.pdf,.geojson,.zip,.xml" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
            <Input label="Titre de la ressource fichier" value={fileTitle} onChange={(e) => setFileTitle(e.target.value)} className="mt-2" />
          </div>
          <div className="border-t border-mist pt-4">
            <p className="mb-2 text-sm text-steel">Ou URL distante</p>
            <Input label="Titre URL" value={urlForm.title} onChange={(e) => setUrlForm({ ...urlForm, title: e.target.value })} />
            <Input label="URL" type="url" value={urlForm.url} onChange={(e) => setUrlForm({ ...urlForm, url: e.target.value })} className="mt-2" />
            <select
              value={urlForm.format}
              onChange={(e) => setUrlForm({ ...urlForm, format: e.target.value })}
              className="mt-2 w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
            >
              <option value="csv">CSV</option>
              <option value="json">JSON</option>
              <option value="xlsx">XLSX</option>
              <option value="pdf">PDF</option>
              <option value="geojson">GeoJSON</option>
            </select>
          </div>
        </div>
      )}

      {error && <p className="mt-4 text-sm text-ember">{error}</p>}

      <div className="mt-6 flex gap-3">
        {step > 1 && step < 3 && (
          <Button variant="outline" onClick={() => setStep(step - 1)} disabled={loading}>
            Retour
          </Button>
        )}
        <Button onClick={handleNext} disabled={loading}>
          {loading ? "En cours…" : step === 3 ? "Terminer" : "Suivant"}
        </Button>
      </div>
    </Card>
  );
}
