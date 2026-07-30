"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

export function RegisterForm() {
  const router = useRouter();
  const [form, setForm] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });

      const data = await response.json();

      if (!response.ok) {
        if (Array.isArray(data.detail)) {
          setError(data.detail.map((d: { msg: string }) => d.msg).join(", "));
        } else {
          setError(typeof data.detail === "string" ? data.detail : "Inscription impossible");
        }
        return;
      }

      router.push("/mon-compte");
      router.refresh();
    } catch {
      setError("Erreur réseau. Vérifiez que l'API est démarrée.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card className="mx-auto max-w-md">
      <CardTitle>Inscription</CardTitle>
      <CardDescription className="mt-2">
        Créez votre compte pour accéder aux fonctionnalités de la plateforme
      </CardDescription>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <Input
            label="Prénom"
            value={form.first_name}
            onChange={(e) => update("first_name", e.target.value)}
            autoComplete="given-name"
          />
          <Input
            label="Nom"
            value={form.last_name}
            onChange={(e) => update("last_name", e.target.value)}
            autoComplete="family-name"
          />
        </div>
        <Input
          label="Email"
          type="email"
          value={form.email}
          onChange={(e) => update("email", e.target.value)}
          required
          autoComplete="email"
        />
        <Input
          label="Mot de passe"
          type="password"
          value={form.password}
          onChange={(e) => update("password", e.target.value)}
          required
          autoComplete="new-password"
        />
        <p className="text-xs text-slate">
          Min. 8 caractères, une majuscule, une minuscule et un chiffre
        </p>

        {error && <p className="text-sm text-ember">{error}</p>}

        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? "Inscription…" : "Créer mon compte"}
        </Button>
      </form>

      <p className="mt-6 text-sm text-steel">
        Déjà un compte ?{" "}
        <Link href="/connexion" className="text-ember hover:underline">
          Se connecter
        </Link>
      </p>
    </Card>
  );
}
