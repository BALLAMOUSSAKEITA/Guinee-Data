import Link from "next/link";
import { NavPill } from "./NavPill";
import { Button } from "@/components/ui/Button";

export function Header() {
  return (
    <header className="border-b border-mist bg-canvas">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <Link href="/" className="font-display text-xl text-graphite">
          Data <span className="text-ember">Guinée</span>
        </Link>

        <NavPill />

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
      </div>
    </header>
  );
}
