"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AuthUser, displayName, isAdmin } from "@/lib/auth";
import { Button } from "@/components/ui/Button";

export function AuthActions() {
  const router = useRouter();
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/auth/me")
      .then((r) => r.json())
      .then((data) => setUser(data))
      .finally(() => setLoading(false));
  }, []);

  async function handleLogout() {
    await fetch("/api/auth/logout", { method: "POST" });
    setUser(null);
    router.push("/");
    router.refresh();
  }

  if (loading) {
    return <div className="h-8 w-24 animate-pulse bg-ash" />;
  }

  if (!user) {
    return (
      <div className="flex items-center gap-2">
        <Link href="/connexion">
          <Button variant="ghost" size="sm">
            Connexion
          </Button>
        </Link>
        <Link href="/inscription">
          <Button variant="primary" size="sm">
            S&apos;inscrire
          </Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2">
      <Link href="/mon-compte">
        <Button variant="ghost" size="sm">
          {displayName(user)}
        </Button>
      </Link>
      <Link href="/producteur/jeux">
        <Button variant="ghost" size="sm">
          Producteur
        </Button>
      </Link>
      {isAdmin(user) && (
        <Link href="/admin/utilisateurs">
          <Button variant="outline" size="sm">
            Admin
          </Button>
        </Link>
      )}
      <Button variant="ghost" size="sm" onClick={handleLogout}>
        Déconnexion
      </Button>
    </div>
  );
}
