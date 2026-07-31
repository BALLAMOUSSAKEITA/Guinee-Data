"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Theme } from "@/lib/datasets";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

export function AdminThemesPanel({ initialThemes }: { initialThemes: Theme[] }) {
  const router = useRouter();
  const [themes, setThemes] = useState(initialThemes);
  const [form, setForm] = useState({ name: "", slug: "", description: "" });

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    const response = await fetch("/api/admin/themes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    if (response.ok) {
      const theme = await response.json();
      setThemes((t) => [...t, theme]);
      setForm({ name: "", slug: "", description: "" });
      router.refresh();
    }
  }

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Thématiques</h1>
      <div className="mt-8 space-y-2">
        {themes.map((t) => (
          <div key={t.id} className="border border-mist p-3 text-sm">
            <span className="text-graphite">{t.name}</span> · <span className="text-steel">{t.slug}</span>
          </div>
        ))}
      </div>
      <Card className="mt-8">
        <CardTitle>Ajouter une thématique</CardTitle>
        <form onSubmit={handleCreate} className="mt-4 space-y-3">
          <Input label="Nom" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          <Input label="Slug" value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} required />
          <Input label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <Button type="submit">Créer</Button>
        </form>
      </Card>
    </div>
  );
}
