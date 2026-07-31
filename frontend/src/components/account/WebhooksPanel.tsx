"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { WEBHOOK_EVENTS, Webhook, WebhookCreated, WebhookDelivery } from "@/lib/webhooks";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function WebhooksPanel() {
  const [webhooks, setWebhooks] = useState<Webhook[]>([]);
  const [url, setUrl] = useState("");
  const [events, setEvents] = useState<string[]>(["dataset.published"]);
  const [newSecret, setNewSecret] = useState<string | null>(null);
  const [deliveries, setDeliveries] = useState<Record<string, WebhookDelivery[]>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/auth/webhooks")
      .then((r) => r.json())
      .then((data) => setWebhooks(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false));
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const response = await fetch("/api/auth/webhooks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, events }),
    });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur");
      return;
    }
    const created = data as WebhookCreated;
    setNewSecret(created.secret);
    setWebhooks((prev) => [
      {
        id: created.id,
        url: created.url,
        secret_prefix: created.secret_prefix,
        events: created.events,
        active: created.active,
        created_at: created.created_at,
      },
      ...prev,
    ]);
    setUrl("");
  }

  async function toggleEvent(event: string) {
    setEvents((prev) =>
      prev.includes(event) ? prev.filter((e) => e !== event) : [...prev, event],
    );
  }

  async function handleDelete(id: string) {
    await fetch(`/api/auth/webhooks/${id}`, { method: "DELETE" });
    setWebhooks((prev) => prev.filter((w) => w.id !== id));
  }

  async function loadDeliveries(id: string) {
    const response = await fetch(`/api/auth/webhooks/${id}/deliveries`);
    if (response.ok) {
      const data = await response.json();
      setDeliveries((prev) => ({ ...prev, [id]: data }));
    }
  }

  return (
    <div>
      <Card className="p-6">
        <CardTitle>Créer un webhook</CardTitle>
        <CardDescription className="mt-2">
          Recevez des POST HTTP signés (HMAC-SHA256) sur votre URL lors des événements catalogue.
        </CardDescription>

        {newSecret && (
          <div className="mt-4 border border-ember/40 bg-ash/50 p-4">
            <p className="text-sm font-medium text-graphite">Secret — copiez-le maintenant</p>
            <code className="mt-2 block break-all text-sm text-ember">{newSecret}</code>
            <Button variant="outline" size="sm" className="mt-3" onClick={() => setNewSecret(null)}>
              J&apos;ai copié le secret
            </Button>
          </div>
        )}

        <form onSubmit={handleCreate} className="mt-6 space-y-4">
          <Input
            placeholder="https://votre-app.com/webhooks/dataguinee"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            required
            type="url"
          />
          <div className="flex flex-wrap gap-3">
            {WEBHOOK_EVENTS.map((ev) => (
              <label key={ev.value} className="flex items-center gap-2 text-sm text-steel">
                <input
                  type="checkbox"
                  checked={events.includes(ev.value)}
                  onChange={() => toggleEvent(ev.value)}
                />
                {ev.label}
              </label>
            ))}
          </div>
          <Button type="submit" variant="primary" disabled={!url || events.length === 0}>
            Créer
          </Button>
        </form>
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      </Card>

      <div className="mt-6 space-y-4">
        {loading ? (
          <div className="h-20 animate-pulse bg-ash" />
        ) : webhooks.length === 0 ? (
          <Card className="p-6 text-center text-steel">Aucun webhook configuré.</Card>
        ) : (
          webhooks.map((wh) => (
            <Card key={wh.id} className="p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className="font-mono text-sm text-graphite">{wh.url}</p>
                  <p className="mt-1 text-xs text-steel">
                    {wh.secret_prefix}… · {wh.events.join(", ")} · {wh.active ? "actif" : "inactif"}
                  </p>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" size="sm" onClick={() => loadDeliveries(wh.id)}>
                    Livraisons
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => handleDelete(wh.id)}>
                    Supprimer
                  </Button>
                </div>
              </div>
              {deliveries[wh.id] && (
                <ul className="mt-4 space-y-1 border-t border-mist pt-3 text-xs text-steel">
                  {deliveries[wh.id].length === 0 ? (
                    <li>Aucune livraison</li>
                  ) : (
                    deliveries[wh.id].map((d) => (
                      <li key={d.id}>
                        {d.event} — {d.status} — {d.response_code ?? "—"} ({d.attempts} tentatives)
                      </li>
                    ))
                  )}
                </ul>
              )}
            </Card>
          ))
        )}
      </div>

      <p className="mt-6 text-sm text-steel">
        Documentation signature :{" "}
        <a href="/developers/webhooks" className="text-ember hover:underline">
          Vérifier les webhooks
        </a>
        {" · "}
        Endpoint API : <code>{API_BASE}/api/v1/webhooks</code>
      </p>
    </div>
  );
}
