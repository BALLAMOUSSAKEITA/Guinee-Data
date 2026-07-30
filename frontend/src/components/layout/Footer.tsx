import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t border-mist bg-ash">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid gap-8 sm:grid-cols-3">
          <div>
            <p className="font-display text-lg text-graphite">Data Guinée</p>
            <p className="mt-2 text-sm text-slate">
              La transparence des données publiques est un levier de développement.
            </p>
          </div>
          <div>
            <p className="text-sm font-medium text-graphite">Plateforme</p>
            <ul className="mt-3 space-y-2 text-sm text-steel">
              <li>
                <Link href="/donnees" className="hover:text-ember">
                  Catalogue
                </Link>
              </li>
              <li>
                <Link href="/developers" className="hover:text-ember">
                  API
                </Link>
              </li>
              <li>
                <Link href="/design-system" className="hover:text-ember">
                  Design system
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <p className="text-sm font-medium text-graphite">Institutionnel</p>
            <ul className="mt-3 space-y-2 text-sm text-steel">
              <li>République de Guinée</li>
              <li>Ministère du Numérique</li>
            </ul>
          </div>
        </div>
        <div className="mt-8 border-t border-mist pt-6 text-xs text-slate">
          © {new Date().getFullYear()} Data Guinée — Licence Ouverte
        </div>
      </div>
    </footer>
  );
}
