import Link from "next/link";
import { NavPill } from "./NavPill";
import { AuthActions } from "./AuthActions";

export function Header() {
  return (
    <header className="border-b border-mist bg-canvas">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <Link href="/" className="font-display text-xl text-graphite">
          Data <span className="text-ember">Guinée</span>
        </Link>

        <NavPill />

        <AuthActions />
      </div>
    </header>
  );
}
