"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Organization, orgTypeLabel } from "@/lib/organizations";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

interface AdminOrganizationsPanelProps {
  initialData: {
    items: Organization[];
    total: number;
    page: number;
    page_size: number;
  };
}

export function AdminOrganizationsPanel({ initialData }: AdminOrganizationsPanelProps) {
  const router = useRouter();
  const [items, setItems] = useState(initialData.items);
  const [loadingId, setLoadingId] = useState<string | null>(null);
  const [error, setError] = useState("");

  async function handleSuspend(orgId: string, name: string) {
    if (!confirm(`Suspendre l'organisation « ${name} » ?`)) return;
    setLoadingId(orgId);
    setError("");

    const response = await fetch(`/api/admin/organizations/${orgId}`, { method: "DELETE" });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      setLoadingId(null);
      return;
    }

    setItems((prev) =>
      prev.map((o) => (o.id === orgId ? { ...o, status: "suspended" } : o)),
    );
    setLoadingId(null);
    router.refresh();
  }

  async function handleActivate(orgId: string) {
    setLoadingId(orgId);
    setError("");

    const response = await fetch(`/api/admin/organizations/${orgId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: "active" }),
    });

    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      setLoadingId(null);
      return;
    }

    const updated = await response.json();
    setItems((prev) => prev.map((o) => (o.id === orgId ? updated : o)));
    setLoadingId(null);
    router.refresh();
  }

  async function handleCertify(orgId: string) {
    setLoadingId(orgId);
    setError("");
    const response = await fetch(`/api/admin/organizations/${orgId}/certify`, { method: "POST" });
    if (!response.ok) {
      const data = await response.json();
      setError(data.detail ?? "Erreur");
      setLoadingId(null);
      return;
    }
    const updated = await response.json();
    setItems((prev) => prev.map((o) => (o.id === orgId ? updated : o)));
    setLoadingId(null);
    router.refresh();
  }

  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Organisations</h1>
      <p className="mt-2 text-steel">
        {initialData.total} organisation{initialData.total > 1 ? "s" : ""} — actives et suspendues
      </p>

      {error && <p className="mt-4 text-sm text-ember">{error}</p>}

      <div className="mt-8 space-y-3">
        {items.map((org) => (
          <Card key={org.id}>
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <CardTitle>{org.name}</CardTitle>
                <CardDescription className="mt-1">
                  {orgTypeLabel(org.org_type)} · {org.member_count} membres · /{org.slug}
                </CardDescription>
              </div>
              <div className="flex items-center gap-3">
                <Badge variant={org.status === "active" ? "ember" : "outline"}>{org.status}</Badge>
                {org.certified && <Badge variant="ember">Certifiée</Badge>}
                {org.status === "active" && !org.certified && (
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={loadingId === org.id}
                    onClick={() => handleCertify(org.id)}
                  >
                    Certifier
                  </Button>
                )}
                {org.status === "active" ? (
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={loadingId === org.id}
                    onClick={() => handleSuspend(org.id, org.name)}
                  >
                    Suspendre
                  </Button>
                ) : (
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={loadingId === org.id}
                    onClick={() => handleActivate(org.id)}
                  >
                    Réactiver
                  </Button>
                )}
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
