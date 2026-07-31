"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { NOTIFICATION_TYPE_LABELS, NotificationPrefs } from "@/lib/notifications";

export function NotificationPreferencesForm() {
  const [prefs, setPrefs] = useState<NotificationPrefs>({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch("/api/auth/notification-preferences")
      .then((r) => r.json())
      .then((data) => setPrefs(data.preferences ?? {}))
      .finally(() => setLoading(false));
  }, []);

  function toggle(type: string, channel: "in_app" | "email") {
    setPrefs((prev) => ({
      ...prev,
      [type]: {
        ...prev[type],
        [channel]: !prev[type]?.[channel],
      },
    }));
  }

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    try {
      const response = await fetch("/api/auth/notification-preferences", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ preferences: prefs }),
      });
      if (response.ok) {
        const data = await response.json();
        setPrefs(data.preferences ?? prefs);
        setMessage("Préférences enregistrées");
      }
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return <div className="h-40 animate-pulse bg-ash" />;
  }

  const types = Object.keys(prefs);

  return (
    <Card className="mt-8 p-6">
      <CardTitle>Préférences de notifications</CardTitle>
      <p className="mt-2 text-sm text-steel">
        Choisissez comment recevoir chaque type de notification.
      </p>

      <form onSubmit={handleSave} className="mt-6">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-mist text-left text-steel">
                <th className="pb-3 pr-4">Type</th>
                <th className="pb-3 px-4 text-center">In-app</th>
                <th className="pb-3 pl-4 text-center">Email</th>
              </tr>
            </thead>
            <tbody>
              {types.map((type) => (
                <tr key={type} className="border-b border-mist/50">
                  <td className="py-3 pr-4 text-graphite">
                    {NOTIFICATION_TYPE_LABELS[type] ?? type}
                  </td>
                  <td className="py-3 px-4 text-center">
                    <input
                      type="checkbox"
                      checked={prefs[type]?.in_app ?? true}
                      onChange={() => toggle(type, "in_app")}
                      className="h-4 w-4 accent-ember"
                    />
                  </td>
                  <td className="py-3 pl-4 text-center">
                    <input
                      type="checkbox"
                      checked={prefs[type]?.email ?? true}
                      onChange={() => toggle(type, "email")}
                      className="h-4 w-4 accent-ember"
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {message && <p className="mt-4 text-sm text-ember">{message}</p>}

        <Button type="submit" variant="primary" className="mt-6" disabled={saving}>
          {saving ? "Enregistrement…" : "Enregistrer"}
        </Button>
      </form>
    </Card>
  );
}
