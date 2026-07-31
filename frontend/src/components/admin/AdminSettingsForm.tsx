"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

interface Settings {
  platform_name: string;
  welcome_text: string;
  support_email: string;
  logo_url: string | null;
}

export function AdminSettingsForm({ initial }: { initial: Settings }) {
  const [form, setForm] = useState(initial);
  const [saved, setSaved] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const response = await fetch("/api/admin/settings", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    if (response.ok) setSaved(true);
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-xl space-y-4">
      <h1 className="font-display text-3xl text-graphite">Paramètres plateforme</h1>
      <Input label="Nom" value={form.platform_name} onChange={(e) => setForm({ ...form, platform_name: e.target.value })} />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Texte d&apos;accueil</label>
        <textarea
          value={form.welcome_text}
          onChange={(e) => setForm({ ...form, welcome_text: e.target.value })}
          rows={3}
          className="w-full border border-mist bg-canvas px-4 py-2.5"
        />
      </div>
      <Input label="Email support" type="email" value={form.support_email} onChange={(e) => setForm({ ...form, support_email: e.target.value })} />
      {saved && <p className="text-sm text-ember">Enregistré.</p>}
      <Button type="submit">Enregistrer</Button>
    </form>
  );
}
