"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { SubscriptionTargetType } from "@/lib/subscriptions";

interface SubscribeButtonProps {
  targetType: SubscriptionTargetType;
  targetId: string;
  loggedIn: boolean;
}

export function SubscribeButton({ targetType, targetId, loggedIn }: SubscribeButtonProps) {
  const [subscribed, setSubscribed] = useState(false);
  const [subscriptionId, setSubscriptionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!loggedIn) {
      setLoading(false);
      return;
    }
    const params = new URLSearchParams({ target_type: targetType, target_id: targetId });
    fetch(`/api/subscriptions/check?${params}`)
      .then((r) => r.json())
      .then((data) => {
        setSubscribed(Boolean(data.subscribed));
        setSubscriptionId(data.subscription_id ?? null);
      })
      .finally(() => setLoading(false));
  }, [loggedIn, targetType, targetId]);

  async function handleToggle() {
    setBusy(true);
    try {
      if (subscribed && subscriptionId) {
        const response = await fetch(`/api/subscriptions/${subscriptionId}`, { method: "DELETE" });
        if (response.ok) {
          setSubscribed(false);
          setSubscriptionId(null);
        }
      } else {
        const response = await fetch("/api/subscriptions", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target_type: targetType, target_id: targetId }),
        });
        if (response.ok) {
          const data = await response.json();
          setSubscribed(true);
          setSubscriptionId(data.id);
        }
      }
    } finally {
      setBusy(false);
    }
  }

  if (!loggedIn) return null;
  if (loading) {
    return <div className="h-9 w-28 animate-pulse bg-ash" />;
  }

  return (
    <Button
      variant={subscribed ? "outline" : "primary"}
      size="sm"
      onClick={handleToggle}
      disabled={busy}
    >
      {subscribed ? "Abonné" : "S'abonner"}
    </Button>
  );
}
