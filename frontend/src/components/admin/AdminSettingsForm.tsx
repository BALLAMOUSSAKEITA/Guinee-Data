"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

interface Settings {
  platform_name: string;
  welcome_text: string;
  support_email: string;
  logo_url: string | null;
  legal_notice: string;
  privacy_policy: string;
  max_upload_mb: number;
  blocked_words: string[];
  maintenance_mode: boolean;
  maintenance_message: string;
}

export function AdminSettingsForm({ initial }: { initial: Settings }) {
  const [form, setForm] = useState({
    ...initial,
    blocked_words_text: (initial.blocked_words ?? []).join(", "),
  });
  const [saved, setSaved] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const blocked_words = form.blocked_words_text
      .split(",")
      .map((w) => w.trim())
      .filter(Boolean);
    const response = await fetch("/api/admin/settings", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        platform_name: form.platform_name,
        welcome_text: form.welcome_text,
        support_email: form.support_email,
        logo_url: form.logo_url,
        legal_notice: form.legal_notice,
        privacy_policy: form.privacy_policy,
        max_upload_mb: form.max_upload_mb,
        blocked_words,
        maintenance_mode: form.maintenance_mode,
        maintenance_message: form.maintenance_message,
      }),
    });
    if (response.ok) setSaved(true);
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-xl space-y-4">
      <h1 className="font-display text-3xl text-graphite">Paramètres plateforme</h1>
      <Input label="Nom" value={form.platform_name} onChange={(e) => setForm({ ...form, platform_name: e.target.value })} />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Texte d&apos;accueil</label>
        <textarea value={form.welcome_text} onChange={(e) => setForm({ ...form, welcome_text: e.target.value })} rows={3} className="w-full border border-mist bg-canvas px-4 py-2.5" />
      </div>
      <Input label="Email support" type="email" value={form.support_email} onChange={(e) => setForm({ ...form, support_email: e.target.value })} />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Mentions légales</label>
        <textarea value={form.legal_notice} onChange={(e) => setForm({ ...form, legal_notice: e.target.value })} rows={3} className="w-full border border-mist bg-canvas px-4 py-2.5" />
      </div>
      <div>
        <label className="mb-1.5 block text-sm text-steel">Politique de confidentialité</label>
        <textarea value={form.privacy_policy} onChange={(e) => setForm({ ...form, privacy_policy: e.target.value })} rows={3} className="w-full border border-mist bg-canvas px-4 py-2.5" />
      </div>
      <Input label="Taille max upload (Mo)" type="number" value={String(form.max_upload_mb)} onChange={(e) => setForm({ ...form, max_upload_mb: Number(e.target.value) })} />
      <div>
        <label className="mb-1.5 block text-sm text-steel">Mots interdits (séparés par virgule)</label>
        <Input value={form.blocked_words_text} onChange={(e) => setForm({ ...form, blocked_words_text: e.target.value })} />
      </div>
      <label className="flex items-center gap-2 text-sm text-graphite">
        <input type="checkbox" checked={form.maintenance_mode} onChange={(e) => setForm({ ...form, maintenance_mode: e.target.checked })} />
        Mode maintenance
      </label>
      {form.maintenance_mode && (
        <div>
          <label className="mb-1.5 block text-sm text-steel">Message maintenance</label>
          <textarea value={form.maintenance_message} onChange={(e) => setForm({ ...form, maintenance_message: e.target.value })} rows={2} className="w-full border border-mist bg-canvas px-4 py-2.5" />
        </div>
      )}
      {saved && <p className="text-sm text-ember">Enregistré.</p>}
      <Button type="submit">Enregistrer</Button>
    </form>
  );
}
