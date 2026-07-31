"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/donnees", label: "Données" },
  { href: "/actualites", label: "Actualités" },
  { href: "/organisations", label: "Organisations" },
  { href: "/reutilisations", label: "Réutilisations" },
  { href: "/statistiques", label: "Statistiques" },
];

export function NavPill() {
  const pathname = usePathname();

  return (
    <nav className="nav-pill hidden items-center gap-1 bg-ash p-1 md:flex">
      {navItems.map((item) => {
        const isActive = pathname === item.href || pathname.startsWith(`${item.href}/`);
        return (
          <Link
            key={item.href}
            href={item.href}
            className={cn(
              "nav-pill px-4 py-2 text-sm transition-colors",
              isActive ? "bg-canvas text-graphite" : "text-steel hover:text-graphite",
            )}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
