"use client";

import { useCallback, useState } from "react";
import { AuthUser } from "@/lib/auth";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

const ROLES = ["utilisateur", "producteur", "admin"];

interface UserListResponse {
  items: AuthUser[];
  total: number;
  page: number;
  page_size: number;
}

interface AdminUsersPanelProps {
  initialData: UserListResponse;
}

export function AdminUsersPanel({ initialData }: AdminUsersPanelProps) {
  const [users, setUsers] = useState(initialData.items);
  const [total, setTotal] = useState(initialData.total);
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const loadUsers = useCallback(async (q?: string) => {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (q) params.set("q", q);
      const response = await fetch(`/api/admin/users?${params}`);
      const data: UserListResponse = await response.json();
      if (!response.ok) {
        setError((data as unknown as { detail: string }).detail ?? "Erreur de chargement");
        return;
      }
      setUsers(data.items);
      setTotal(data.total);
    } catch {
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  }, []);

  async function toggleRole(user: AuthUser, role: string) {
    const newRoles = user.roles.includes(role)
      ? user.roles.filter((r) => r !== role)
      : [...user.roles, role];

    if (newRoles.length === 0) return;

    const response = await fetch("/api/admin/users", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ userId: user.id, roles: newRoles }),
    });

    if (response.ok) {
      loadUsers(search);
    }
  }

  async function deactivateUser(userId: string) {
    if (!confirm("Désactiver cet utilisateur ?")) return;

    const response = await fetch(`/api/admin/users?userId=${userId}`, {
      method: "DELETE",
    });

    if (response.ok) {
      loadUsers(search);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl text-graphite">Utilisateurs</h1>
        <CardDescription className="mt-2">
          {total} utilisateur{total > 1 ? "s" : ""} enregistré{total > 1 ? "s" : ""}
        </CardDescription>
      </div>

      <div className="flex gap-3">
        <Input
          placeholder="Rechercher par email ou nom…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
        <Button variant="secondary" onClick={() => loadUsers(search)}>
          Rechercher
        </Button>
      </div>

      {error && <p className="text-sm text-ember">{error}</p>}
      {loading && <p className="text-sm text-slate">Chargement…</p>}

      <div className="space-y-4">
        {users.map((user) => (
          <Card key={user.id}>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <CardTitle>
                  {[user.first_name, user.last_name].filter(Boolean).join(" ") || user.email}
                </CardTitle>
                <CardDescription>{user.email}</CardDescription>
                <div className="mt-2 flex flex-wrap gap-1">
                  {ROLES.map((role) => (
                    <button key={role} type="button" onClick={() => toggleRole(user, role)}>
                      <Badge variant={user.roles.includes(role) ? "ember" : "outline"}>
                        {role}
                      </Badge>
                    </button>
                  ))}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={user.is_active ? "default" : "outline"}>
                  {user.is_active ? "Actif" : "Inactif"}
                </Badge>
                {user.is_active && (
                  <Button variant="outline" size="sm" onClick={() => deactivateUser(user.id)}>
                    Désactiver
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
