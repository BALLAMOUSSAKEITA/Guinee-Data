"use client";

import { useState } from "react";
import { AuditLogList } from "@/lib/moderation";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

export function AdminAuditPanel({ initial }: { initial: AuditLogList }) {
  const [data, setData] = useState(initial);
  const [actionFilter, setActionFilter] = useState("");

  async function applyFilter() {
    const params = new URLSearchParams();
    if (actionFilter) params.set("action", actionFilter);
    const response = await fetch(`/api/admin/audit-logs?${params.toString()}`);
    if (response.ok) setData(await response.json());
  }

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Journal d&apos;audit</h1>
      <p className="mt-2 text-steel">Traçabilité des actions sensibles (rétention 1 an)</p>

      <form
        onSubmit={(e) => { e.preventDefault(); applyFilter(); }}
        className="mt-6 flex flex-wrap gap-4"
      >
        <Input label="Filtrer par action" value={actionFilter} onChange={(e) => setActionFilter(e.target.value)} />
        <Button type="submit" className="self-end">Filtrer</Button>
      </form>

      <div className="mt-8 space-y-2">
        {data.items.length === 0 ? (
          <p className="text-steel">Aucune entrée.</p>
        ) : (
          data.items.map((log) => (
            <Card key={log.id}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <CardTitle className="text-base">{log.action}</CardTitle>
                  <p className="mt-1 text-sm text-steel">
                    {log.resource_type}
                    {log.resource_id ? ` · ${log.resource_id.slice(0, 8)}…` : ""}
                  </p>
                  {log.user_email && (
                    <p className="text-xs text-steel">Par {log.user_email}</p>
                  )}
                </div>
                <span className="text-xs text-slate">
                  {new Date(log.created_at).toLocaleString("fr-FR")}
                </span>
              </div>
            </Card>
          ))
        )}
      </div>
      <p className="mt-4 text-sm text-steel">{data.total} entrée(s)</p>
    </div>
  );
}
