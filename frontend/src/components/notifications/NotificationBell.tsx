"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { formatNotificationDate, Notification } from "@/lib/notifications";

export function NotificationBell() {
  const router = useRouter();
  const [count, setCount] = useState(0);
  const [items, setItems] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);
  const [visible, setVisible] = useState(false);
  const panelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetch("/api/auth/me")
      .then((r) => r.json())
      .then((user) => {
        if (user?.id) setVisible(true);
      });
  }, []);

  useEffect(() => {
    if (!visible) return;
    fetch("/api/notifications/unread-count")
      .then((r) => (r.ok ? r.json() : { count: 0 }))
      .then((data) => setCount(data.count ?? 0));
  }, [visible, open]);

  useEffect(() => {
    if (!open || !visible) return;
    fetch("/api/notifications?page=1&page_size=8")
      .then((r) => (r.ok ? r.json() : { items: [] }))
      .then((data) => setItems(data.items ?? []));
  }, [open, visible]);

  useEffect(() => {
    function onClickOutside(e: MouseEvent) {
      if (panelRef.current && !panelRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    if (open) document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, [open]);

  async function markRead(id: string, link: string | null) {
    await fetch(`/api/notifications/${id}/read`, { method: "PATCH" });
    setCount((c) => Math.max(0, c - 1));
    setOpen(false);
    if (link) router.push(link);
  }

  if (!visible) return null;

  return (
    <div className="relative" ref={panelRef}>
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="relative rounded-md p-2 text-steel hover:bg-ash hover:text-graphite"
        aria-label="Notifications"
      >
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="h-5 w-5">
          <path strokeLinecap="round" strokeLinejoin="round" d="M14.857 17.082a23.848 23.848 0 005.454-1.31A8.967 8.967 0 0118 9.75v-.7V9A6 6 0 006 9v.75a8.967 8.967 0 01-2.312 6.022c1.733.64 3.56 1.085 5.455 1.31m5.714 0a24.255 24.255 0 01-5.714 0m5.714 0a3 3 0 11-5.714 0" />
        </svg>
        {count > 0 && (
          <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-ember px-1 text-[10px] font-medium text-white">
            {count > 99 ? "99+" : count}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 z-50 mt-2 w-80 border border-mist bg-canvas shadow-lg">
          <div className="flex items-center justify-between border-b border-mist px-4 py-3">
            <span className="text-sm font-medium text-graphite">Notifications</span>
            <Link href="/mon-compte/notifications" className="text-xs text-ember hover:underline" onClick={() => setOpen(false)}>
              Tout voir
            </Link>
          </div>
          <ul className="max-h-80 overflow-y-auto">
            {items.length === 0 ? (
              <li className="px-4 py-6 text-center text-sm text-steel">Aucune notification</li>
            ) : (
              items.map((n) => (
                <li key={n.id}>
                  <button
                    type="button"
                    onClick={() => markRead(n.id, n.link)}
                    className={`w-full px-4 py-3 text-left hover:bg-ash ${!n.read ? "bg-ash/50" : ""}`}
                  >
                    <p className="text-sm font-medium text-graphite">{n.title}</p>
                    <p className="mt-0.5 line-clamp-2 text-xs text-steel">{n.message}</p>
                    <p className="mt-1 text-[10px] text-slate">{formatNotificationDate(n.created_at)}</p>
                  </button>
                </li>
              ))
            )}
          </ul>
        </div>
      )}
    </div>
  );
}
