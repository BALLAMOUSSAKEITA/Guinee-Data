"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { ApiKey, ApiKeyCreated } from "@/lib/api-keys";

export function ApiKeysPanel() {
  const [keys, setKeys] = useState<ApiKey[]>([]);
  const [name, setName] = useState("");
  const [newKey, setNewKey] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/auth/api-keys")
      .then((r) => r.json())
      .then((data) => setKeys(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false));
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const response = await fetch("/api/auth/api-keys", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim() }),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(data.detail ?? "Erreur lors de la création");
        return;
      }
      const created = data as ApiKeyCreated;
      setNewKey(created.key);
      setKeys((prev) => [
        {
          id: created.id,
          name: created.name,
          key_prefix: created.key_prefix,
          created_at: created.created_at,
          last_used_at: created.last_used_at,
        },
        ...prev,
      ]);
      setName("");
    } finally {
      setBusy(false);
    }
  }

  async function handleRevoke(id: string) {
    const response = await fetch(`/api/auth/api-keys/${id}`, { method: "DELETE" });
    if (response.ok) {
      setKeys((prev) => prev.filter((k) => k.id !== id));
    }
  }

  const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

  return (
    <div>
      <Card className="p-6">
        <CardTitle>Clés API</CardTitle>
        <CardDescription className="mt-2">
          Utilisez une clé API pour un quota de 1000 requêtes/min sur{" "}
          <code className="text-sm">{apiBase}/api/v1/</code>.
          En-tête : <code className="text-sm">Authorization: Bearer dg_live_…</code>
        </CardDescription>

        {newKey && (
          <div className="mt-4 border border-ember/40 bg-ash/50 p-4">
            <p className="text-sm font-medium text-graphite">Copiez votre clé maintenant — elle ne sera plus affichée.</p>
            <code className="mt-2 block break-all text-sm text-ember">{newKey}</code>
            <Button variant="outline" size="sm" className="mt-3" onClick={() => setNewKey(null)}>
              J&apos;ai copié la clé
            </Button>
          </div>
        )}

        <form onSubmit={handleCreate} className="mt-6 flex flex-wrap gap-3">
          <Input
            placeholder="Nom de la clé (ex. Mon application)"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            className="max-w-xs"
          />
          <Button type="submit" variant="primary" disabled={busy || !name.trim()}>
            Générer une clé
          </Button>
        </form>
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      </Card>

      <div className="mt-6">
        {loading ? (
          <div className="h-20 animate-pulse bg-ash" />
        ) : keys.length === 0 ? (
          <Card className="p-6 text-center text-steel">Aucune clé API active.</Card>
        ) : (
          <ul className="space-y-3">
            {keys.map((key) => (
              <li key={key.id}>
                <Card className="flex flex-wrap items-center justify-between gap-3 p-4">
                  <div>
                    <p className="font-medium text-graphite">{key.name}</p>
                    <p className="text-xs text-steel">
                      {key.key_prefix}… · créée le{" "}
                      {new Date(key.created_at).toLocaleDateString("fr-FR")}
                      {key.last_used_at &&
                        ` · dernière utilisation ${new Date(key.last_used_at).toLocaleDateString("fr-FR")}`}
                    </p>
                  </div>
                  <Button variant="outline" size="sm" onClick={() => handleRevoke(key.id)}>
                    Révoquer
                  </Button>
                </Card>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
