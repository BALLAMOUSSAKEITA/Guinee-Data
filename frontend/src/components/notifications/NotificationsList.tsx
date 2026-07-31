"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import {
  formatNotificationDate,
  Notification,
  NOTIFICATION_TYPE_LABELS,
} from "@/lib/notifications";

export function NotificationsList() {
  const router = useRouter();
  const [items, setItems] = useState<Notification[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const pageSize = 20;

  useEffect(() => {
    setLoading(true);
    fetch(`/api/notifications?page=${page}&page_size=${pageSize}`)
      .then((r) => r.json())
      .then((data) => {
        setItems(data.items ?? []);
        setTotal(data.total ?? 0);
      })
      .finally(() => setLoading(false));
  }, [page]);

  async function markAllRead() {
    await fetch("/api/notifications/read-all", { method: "POST" });
    setItems((prev) => prev.map((n) => ({ ...n, read: true })));
    router.refresh();
  }

  async function markRead(id: string) {
    await fetch(`/api/notifications/${id}/read`, { method: "PATCH" });
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
  }

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <p className="text-sm text-steel">{total} notification{total !== 1 ? "s" : ""}</p>
        <Button variant="outline" size="sm" onClick={markAllRead}>
          Tout marquer comme lu
        </Button>
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-20 animate-pulse bg-ash" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <Card className="p-8 text-center text-steel">Aucune notification pour le moment.</Card>
      ) : (
        <ul className="space-y-2">
          {items.map((n) => (
            <li key={n.id}>
              <Card className={`p-4 ${!n.read ? "border-ember/30 bg-ash/30" : ""}`}>
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="flex-1">
                    <p className="text-xs text-slate">
                      {NOTIFICATION_TYPE_LABELS[n.notification_type] ?? n.notification_type}
                    </p>
                    <p className="mt-1 font-medium text-graphite">{n.title}</p>
                    <p className="mt-1 text-sm text-steel">{n.message}</p>
                    <p className="mt-2 text-xs text-slate">{formatNotificationDate(n.created_at)}</p>
                  </div>
                  <div className="flex gap-2">
                    {n.link && (
                      <Link href={n.link}>
                        <Button variant="ghost" size="sm" onClick={() => markRead(n.id)}>
                          Voir
                        </Button>
                      </Link>
                    )}
                    {!n.read && (
                      <Button variant="outline" size="sm" onClick={() => markRead(n.id)}>
                        Lu
                      </Button>
                    )}
                  </div>
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}

      {totalPages > 1 && (
        <div className="mt-6 flex justify-center gap-2">
          <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            Précédent
          </Button>
          <span className="flex items-center px-3 text-sm text-steel">
            {page} / {totalPages}
          </span>
          <Button variant="outline" size="sm" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
            Suivant
          </Button>
        </div>
      )}
    </div>
  );
}
