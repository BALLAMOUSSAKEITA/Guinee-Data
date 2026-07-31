"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Organization, ORG_TYPES } from "@/lib/organizations";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

interface OrganizationEditFormProps {
  organization: Organization;
}

export function OrganizationEditForm({ organization }: OrganizationEditFormProps) {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [form, setForm] = useState({
    name: organization.name,
    description: organization.description ?? "",
    website: organization.website ?? "",
    org_type: organization.org_type ?? "autre",
  });
  const [logoPreview, setLogoPreview] = useState<string | null>(organization.logo_url);
  const [logoFile, setLogoFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function handleLogoChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    const allowed = ["image/png", "image/jpeg", "image/jpg", "image/svg+xml"];
    if (!allowed.includes(file.type)) {
      setError("Format non supporté (PNG, JPG, SVG)");
      return;
    }
    if (file.size > 2 * 1024 * 1024) {
      setError("Fichier trop volumineux (max 2 Mo)");
      return;
    }

    setError("");
    setLogoFile(file);
    setLogoPreview(URL.createObjectURL(file));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`/api/organizations/${organization.id}`, {
        method: "PATCH",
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
        setError(data.detail ?? "Erreur lors de la modification");
        setLoading(false);
        return;
      }

      if (logoFile) {
        const uploadForm = new FormData();
        uploadForm.append("file", logoFile);
        const logoResponse = await fetch(`/api/organizations/${organization.id}`, {
          method: "POST",
          body: uploadForm,
        });
        if (!logoResponse.ok) {
          const logoData = await logoResponse.json();
          setError(logoData.detail ?? "Erreur lors de l'upload du logo");
          setLoading(false);
          return;
        }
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
      <CardTitle>Modifier l&apos;organisation</CardTitle>
      <CardDescription className="mt-2">{organization.name}</CardDescription>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <div>
          <label className="mb-1.5 block text-sm text-steel">Logo</label>
          <div className="flex items-center gap-4">
            {logoPreview ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={logoPreview} alt="Logo" className="h-16 w-16 object-contain border border-mist" />
            ) : (
              <div className="flex h-16 w-16 items-center justify-center bg-ash text-steel">
                {form.name.charAt(0) || "?"}
              </div>
            )}
            <Button type="button" variant="outline" size="sm" onClick={() => fileInputRef.current?.click()}>
              Choisir un logo
            </Button>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/png,image/jpeg,image/jpg,image/svg+xml"
              className="hidden"
              onChange={handleLogoChange}
            />
          </div>
          <p className="mt-1 text-xs text-slate">PNG, JPG ou SVG — max 2 Mo</p>
        </div>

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

        <div className="flex gap-3">
          <Button type="submit" disabled={loading}>
            {loading ? "Enregistrement…" : "Enregistrer"}
          </Button>
          <Button type="button" variant="outline" onClick={() => router.back()}>
            Annuler
          </Button>
        </div>
      </form>
    </Card>
  );
}
