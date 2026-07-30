"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { ORG_TYPES } from "@/lib/organizations";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

export function OrganizationForm() {
  const router = useRouter();
  const [form, setForm] = useState({
    name: "",
    description: "",
    website: "",
    org_type: "agence",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch("/api/organizations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.name,
          description: form.description || null,
          website: form.website || null,
          org_type: form.org_type,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.detail ?? "Erreur lors de la création");
        return;
      }

      router.push(`/organisations/${data.slug}`);
      router.refresh();
    } catch {
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card className="mx-auto max-w-2xl">
      <CardTitle>Nouvelle organisation</CardTitle>
      <CardDescription className="mt-2">
        Inscrivez votre administration ou entité productrice de données publiques.
      </CardDescription>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <Input
          label="Nom de l'organisation"
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          required
        />
        <div>
          <label className="mb-1.5 block text-sm text-steel">Type</label>
          <select
            value={form.org_type}
            onChange={(e) => setForm({ ...form, org_type: e.target.value })}
            className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite focus:border-ember focus:outline-none"
          >
            {ORG_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="mb-1.5 block text-sm text-steel">Description</label>
          <textarea
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            rows={4}
            className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite focus:border-ember focus:outline-none"
          />
        </div>
        <Input
          label="Site web (optionnel)"
          type="url"
          value={form.website}
          onChange={(e) => setForm({ ...form, website: e.target.value })}
          placeholder="https://..."
        />

        {error && <p className="text-sm text-ember">{error}</p>}

        <Button type="submit" disabled={loading}>
          {loading ? "Création…" : "Créer l'organisation"}
        </Button>
      </form>
    </Card>
  );
}
