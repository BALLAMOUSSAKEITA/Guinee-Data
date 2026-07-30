"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AuthUser } from "@/lib/auth";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

interface ProfileFormProps {
  user: AuthUser;
}

export function ProfileForm({ user }: ProfileFormProps) {
  const router = useRouter();
  const [profile, setProfile] = useState({
    first_name: user.first_name ?? "",
    last_name: user.last_name ?? "",
  });
  const [passwords, setPasswords] = useState({
    current_password: "",
    new_password: "",
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleProfileUpdate(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setMessage("");
    setLoading(true);

    try {
      const response = await fetch("/api/auth/profile", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(profile),
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.detail ?? "Erreur de mise à jour");
        return;
      }

      setMessage("Profil mis à jour");
      router.refresh();
    } catch {
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  }

  async function handlePasswordChange(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setMessage("");
    setLoading(true);

    try {
      const response = await fetch("/api/auth/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(passwords),
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.detail ?? "Erreur de changement de mot de passe");
        return;
      }

      setMessage("Mot de passe mis à jour");
      setPasswords({ current_password: "", new_password: "" });
    } catch {
      setError("Erreur réseau");
    } finally {
      setLoading(false);
    }
  }

  async function handleLogout() {
    await fetch("/api/auth/logout", { method: "POST" });
    router.push("/");
    router.refresh();
  }

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <div>
        <h1 className="font-display text-3xl text-graphite">Mon compte</h1>
        <p className="mt-2 text-steel">{user.email}</p>
        <div className="mt-3 flex gap-2">
          {user.roles.map((role) => (
            <Badge key={role} variant="ember">
              {role}
            </Badge>
          ))}
        </div>
      </div>

      {message && <p className="text-sm text-ember">{message}</p>}
      {error && <p className="text-sm text-ember">{error}</p>}

      <Card>
        <CardTitle>Informations personnelles</CardTitle>
        <form onSubmit={handleProfileUpdate} className="mt-4 space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label="Prénom"
              value={profile.first_name}
              onChange={(e) => setProfile({ ...profile, first_name: e.target.value })}
            />
            <Input
              label="Nom"
              value={profile.last_name}
              onChange={(e) => setProfile({ ...profile, last_name: e.target.value })}
            />
          </div>
          <Button type="submit" disabled={loading}>
            Enregistrer
          </Button>
        </form>
      </Card>

      <Card variant="ash">
        <CardTitle>Changer le mot de passe</CardTitle>
        <form onSubmit={handlePasswordChange} className="mt-4 space-y-4">
          <Input
            label="Mot de passe actuel"
            type="password"
            value={passwords.current_password}
            onChange={(e) =>
              setPasswords({ ...passwords, current_password: e.target.value })
            }
            required
          />
          <Input
            label="Nouveau mot de passe"
            type="password"
            value={passwords.new_password}
            onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })}
            required
          />
          <Button type="submit" variant="secondary" disabled={loading}>
            Mettre à jour le mot de passe
          </Button>
        </form>
      </Card>

      <Button variant="outline" onClick={handleLogout}>
        Se déconnecter
      </Button>
    </div>
  );
}
