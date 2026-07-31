"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Input } from "@/components/ui/Input";

interface SearchBarProps {
  initialQuery?: string;
  placeholder?: string;
  className?: string;
  debounceMs?: number;
  autoRedirect?: boolean;
}

export function SearchBar({
  initialQuery = "",
  placeholder = "Rechercher un jeu de données…",
  className,
  debounceMs = 300,
  autoRedirect = true,
}: SearchBarProps) {
  const router = useRouter();
  const [query, setQuery] = useState(initialQuery);

  useEffect(() => {
    if (!autoRedirect) return;
    const timer = setTimeout(() => {
      const trimmed = query.trim();
      const params = new URLSearchParams();
      if (trimmed) params.set("q", trimmed);
      const url = params.toString() ? `/donnees?${params}` : "/donnees";
      if (window.location.pathname === "/donnees" || window.location.pathname.startsWith("/donnees/thematiques")) {
        router.push(url);
      }
    }, debounceMs);
    return () => clearTimeout(timer);
  }, [query, debounceMs, autoRedirect, router]);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = query.trim();
    const params = new URLSearchParams();
    if (trimmed) params.set("q", trimmed);
    router.push(params.toString() ? `/donnees?${params}` : "/donnees");
  }

  return (
    <form onSubmit={handleSubmit} className={className} role="search" aria-label="Recherche de jeux de données">
      <Input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        aria-label="Termes de recherche"
        className="w-full"
      />
    </form>
  );
}
