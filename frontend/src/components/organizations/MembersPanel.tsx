"use client";

import { useState } from "react";
import { OrgMember } from "@/lib/organizations";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

const ROLES = [
  { value: "org_admin", label: "Admin org" },
  { value: "contributor", label: "Contributeur" },
  { value: "reader", label: "Lecteur" },
];

interface MembersPanelProps {
  orgId: string;
  initialMembers: OrgMember[];
}

export function MembersPanel({ orgId, initialMembers }: MembersPanelProps) {
  const [members, setMembers] = useState(initialMembers);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("contributor");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function loadMembers() {
    const response = await fetch(`/api/organizations/${orgId}/members`);
    if (response.ok) {
      setMembers(await response.json());
    }
  }

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    const response = await fetch(`/api/organizations/${orgId}/members`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, role }),
    });

    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur");
      setLoading(false);
      return;
    }

    setEmail("");
    await loadMembers();
    setLoading(false);
  }

  async function handleRemove(userId: string) {
    if (!confirm("Retirer ce membre ?")) return;
    await fetch(`/api/organizations/${orgId}/members?userId=${userId}`, {
      method: "DELETE",
    });
    await loadMembers();
  }

  async function handleTransfer(userId: string) {
    if (!confirm("Transférer le rôle org_admin à ce membre ?")) return;
    await fetch(`/api/organizations/${orgId}/members/${userId}/transfer-admin`, {
      method: "POST",
    });
    await loadMembers();
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardTitle>Membres ({members.length})</CardTitle>
        <CardDescription>Gérez les accès à votre organisation.</CardDescription>

        <div className="mt-4 space-y-3">
          {members.map((m) => (
            <div key={m.user_id} className="flex items-center justify-between border border-mist p-3">
              <div>
                <p className="text-graphite">{m.email}</p>
                <p className="text-sm text-slate">
                  {[m.first_name, m.last_name].filter(Boolean).join(" ")}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="ember">{m.role}</Badge>
                <Button variant="ghost" size="sm" onClick={() => handleRemove(m.user_id)}>
                  Retirer
                </Button>
                {m.role !== "org_admin" && (
                  <Button variant="outline" size="sm" onClick={() => handleTransfer(m.user_id)}>
                    Nommer admin
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card variant="ash">
        <CardTitle>Ajouter un membre</CardTitle>
        <form onSubmit={handleAdd} className="mt-4 space-y-3">
          <Input
            label="Email de l'utilisateur"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="agent@ministere.gn"
            required
          />
          <select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite"
          >
            {ROLES.map((r) => (
              <option key={r.value} value={r.value}>
                {r.label}
              </option>
            ))}
          </select>
          {error && <p className="text-sm text-ember">{error}</p>}
          <Button type="submit" disabled={loading}>
            Ajouter
          </Button>
        </form>
      </Card>
    </div>
  );
}
