"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { REUSE_TYPES, ReuseType } from "@/lib/reuses";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

interface DatasetOption {
  id: string;
  title: string;
  slug: string;
}

export function ReuseForm() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [url, setUrl] = useState("");
  const [reuseType, setReuseType] = useState<ReuseType>("application");
  const [search, setSearch] = useState("");
  const [options, setOptions] = useState<DatasetOption[]>([]);
  const [selected, setSelected] = useState<DatasetOption[]>([]);
  const [image, setImage] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function searchDatasets(q: string) {
    setSearch(q);
    if (q.length < 2) {
      setOptions([]);
      return;
    }
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const response = await fetch(`${base}/catalog/datasets?q=${encodeURIComponent(q)}&page_size=8`);
    if (!response.ok) return;
    const data = await response.json();
    setOptions(
      data.items.map((d: { id: string; title: string; slug: string }) => ({
        id: d.id,
        title: d.title,
        slug: d.slug,
      })),
    );
  }

  function addDataset(ds: DatasetOption) {
    if (!selected.find((s) => s.id === ds.id)) {
      setSelected([...selected, ds]);
    }
    setSearch("");
    setOptions([]);
  }

  async function handleSubmit(e: React.FormEvent, submit: boolean) {
    e.preventDefault();
    setError("");
    if (description.length < 50) {
      setError("La description doit contenir au moins 50 caractères");
      return;
    }
    if (selected.length === 0) {
      setError("Associez au moins un jeu de données publié");
      return;
    }
    setLoading(true);
    try {
      const response = await fetch("/api/reuses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title,
          description,
          url,
          reuse_type: reuseType,
          dataset_ids: selected.map((s) => s.id),
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(data.detail ?? "Erreur lors de la création");
        return;
      }

      if (image) {
        const formData = new FormData();
        formData.append("file", image);
        await fetch(`/api/reuses/${data.slug}/image`, { method: "POST", body: formData });
      }

      if (submit) {
        const submitRes = await fetch(`/api/reuses/${data.slug}/submit`, { method: "POST" });
        if (!submitRes.ok) {
          const submitData = await submitRes.json();
          setError(submitData.detail ?? "Erreur lors de la soumission");
          return;
        }
      }

      router.push(`/reutilisations/${data.slug}`);
      router.refresh();
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="max-w-2xl space-y-6">
      <h1 className="font-display text-3xl text-graphite">Nouvelle réutilisation</h1>
      <p className="text-steel">Partagez votre application ou visualisation utilisant des données publiques.</p>

      <Input label="Titre" value={title} onChange={(e) => setTitle(e.target.value)} required />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Description (min. 50 caractères)</label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={5}
          required
          className="w-full border border-mist bg-canvas px-4 py-2.5"
        />
      </div>
      <Input label="URL de l'application" type="url" value={url} onChange={(e) => setUrl(e.target.value)} required />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Type</label>
        <select
          value={reuseType}
          onChange={(e) => setReuseType(e.target.value as ReuseType)}
          className="w-full border border-mist bg-canvas px-4 py-2.5"
        >
          {REUSE_TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </div>

      <div>
        <label className="mb-1.5 block text-sm text-steel">Jeux de données associés</label>
        <Input
          value={search}
          onChange={(e) => searchDatasets(e.target.value)}
          placeholder="Rechercher un jeu publié…"
        />
        {options.length > 0 && (
          <ul className="mt-2 border border-mist bg-canvas">
            {options.map((o) => (
              <li key={o.id}>
                <button
                  type="button"
                  onClick={() => addDataset(o)}
                  className="w-full px-4 py-2 text-left text-sm hover:bg-ash"
                >
                  {o.title}
                </button>
              </li>
            ))}
          </ul>
        )}
        <div className="mt-2 flex flex-wrap gap-2">
          {selected.map((s) => (
            <span key={s.id} className="flex items-center gap-1 border border-mist px-2 py-1 text-sm">
              {s.title}
              <button type="button" onClick={() => setSelected(selected.filter((x) => x.id !== s.id))} className="text-steel">×</button>
            </span>
          ))}
        </div>
      </div>

      <div>
        <label className="mb-1.5 block text-sm text-steel">Capture d&apos;écran (optionnel)</label>
        <input type="file" accept="image/png,image/jpeg,image/webp" onChange={(e) => setImage(e.target.files?.[0] ?? null)} />
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      <div className="flex flex-wrap gap-3">
        <Button type="button" disabled={loading} onClick={(e) => handleSubmit(e, false)}>
          Enregistrer brouillon
        </Button>
        <Button type="button" disabled={loading} onClick={(e) => handleSubmit(e, true)}>
          Soumettre pour validation
        </Button>
      </div>
    </form>
  );
}
