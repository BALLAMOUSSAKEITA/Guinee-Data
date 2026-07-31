"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import {
  Subscription,
  subscriptionLink,
  subscriptionTypeLabel,
} from "@/lib/subscriptions";

export function SubscriptionsList() {
  const [items, setItems] = useState<Subscription[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/subscriptions")
      .then((r) => r.json())
      .then((data) => setItems(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false));
  }, []);

  async function unsubscribe(id: string) {
    const response = await fetch(`/api/subscriptions/${id}`, { method: "DELETE" });
    if (response.ok) {
      setItems((prev) => prev.filter((s) => s.id !== id));
    }
  }

  if (loading) {
    return (
      <div className="space-y-3">
        {[1, 2].map((i) => (
          <div key={i} className="h-16 animate-pulse bg-ash" />
        ))}
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <Card className="p-8 text-center text-steel">
        Vous n&apos;avez aucun abonnement. Suivez un jeu de données ou une organisation depuis leur fiche.
      </Card>
    );
  }

  return (
    <ul className="space-y-3">
      {items.map((sub) => (
        <li key={sub.id}>
          <Card className="flex flex-wrap items-center justify-between gap-3 p-4">
            <div>
              <p className="text-xs text-slate">{subscriptionTypeLabel(sub.target_type)}</p>
              <Link href={subscriptionLink(sub)} className="font-medium text-graphite hover:text-ember">
                {sub.target_name ?? "Sans titre"}
              </Link>
              <p className="mt-1 text-xs text-steel">
                Abonné depuis {new Date(sub.created_at).toLocaleDateString("fr-FR")}
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={() => unsubscribe(sub.id)}>
              Se désabonner
            </Button>
          </Card>
        </li>
      ))}
    </ul>
  );
}
