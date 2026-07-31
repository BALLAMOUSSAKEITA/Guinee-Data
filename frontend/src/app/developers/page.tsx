import Link from "next/link";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { EndpointExamples } from "@/components/developers/EndpointExamples";
import { API_BASE } from "@/lib/developers-docs";

export const metadata = {
  title: "Documentation API — Développeurs",
};

const SECTIONS = [
  { id: "introduction", label: "Introduction" },
  { id: "auth", label: "Authentification" },
  { id: "endpoints", label: "Endpoints" },
  { id: "exports", label: "Exports" },
  { id: "limits", label: "Limites" },
  { id: "changelog", label: "Changelog" },
];

export default function DevelopersPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-5xl flex-col gap-10 lg:flex-row">
        <nav className="lg:w-48 lg:shrink-0">
          <p className="mb-3 text-xs font-medium uppercase tracking-wide text-slate">Documentation</p>
          <ul className="space-y-2 text-sm">
            {SECTIONS.map((s) => (
              <li key={s.id}>
                <a href={`#${s.id}`} className="text-steel hover:text-ember">
                  {s.label}
                </a>
              </li>
            ))}
            <li>
              <Link href="/developers/quickstart" className="text-ember hover:underline">
                Quickstart →
              </Link>
            </li>
            <li>
              <Link href="/developers/python" className="text-ember hover:underline">
                SDK Python →
              </Link>
            </li>
            <li>
              <Link href="/developers/webhooks" className="text-ember hover:underline">
                Webhooks →
              </Link>
            </li>
          </ul>
        </nav>

        <div className="min-w-0 flex-1">
          <h1 className="font-display text-4xl text-graphite">API développeurs</h1>
          <p className="mt-4 text-lg text-steel">
            Documentation de l&apos;API REST v1 — catalogue open data de la Guinée.
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <a href={`${API_BASE}/api/v1/docs`} target="_blank" rel="noopener noreferrer">
              <Button variant="primary">Swagger UI</Button>
            </a>
            <a href={`${API_BASE}/api/v1/redoc`} target="_blank" rel="noopener noreferrer">
              <Button variant="outline">ReDoc</Button>
            </a>
            <a href={`${API_BASE}/api/v1/openapi.json`} target="_blank" rel="noopener noreferrer">
              <Button variant="outline">openapi.json</Button>
            </a>
            <Link href="/mon-compte/api">
              <Button variant="ghost">Clés API</Button>
            </Link>
            <Link href="/developers/python">
              <Button variant="ghost">SDK Python</Button>
            </Link>
          </div>

          <section id="introduction" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Introduction</h2>
            <p className="mt-3 text-steel leading-relaxed">
              L&apos;API publique permet d&apos;accéder en lecture au catalogue : jeux de données,
              organisations, thématiques et exports de métadonnées. Base URL :{" "}
              <code className="text-sm">{API_BASE}/api/v1/</code>
            </p>
            <p className="mt-2 text-sm text-steel">
              Version actuelle : <strong>v1</strong> — header optionnel{" "}
              <code>Accept-Version: v1</code>
            </p>
          </section>

          <section id="auth" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Authentification</h2>
            <Card className="mt-4 p-6">
              <CardTitle>Lecture publique</CardTitle>
              <CardDescription className="mt-2">
                Aucune authentification requise pour consulter le catalogue.
              </CardDescription>
              <CardTitle className="mt-6">Clé API (optionnelle)</CardTitle>
              <CardDescription className="mt-2">
                Quota élevé (1000 req/min) via{" "}
                <code>Authorization: Bearer dg_live_VOTRE_CLE</code>.
                Générez une clé depuis{" "}
                <Link href="/mon-compte/api" className="text-ember hover:underline">
                  Mon compte → Clés API
                </Link>
                .
              </CardDescription>
            </Card>
          </section>

          <section id="endpoints" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Endpoints</h2>
            <div className="mt-6">
              <EndpointExamples />
            </div>
          </section>

          <section id="exports" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Exports métadonnées</h2>
            <Card className="mt-4 p-6">
              <ul className="space-y-2 text-sm text-steel">
                <li>
                  <code>GET /api/v1/export/datasets.json</code> — JSON complet
                </li>
                <li>
                  <code>GET /api/v1/export/datasets.csv</code> — CSV (Excel/LibreOffice)
                </li>
                <li>
                  <code>GET /api/v1/export/datasets.xml</code> — XML well-formed
                </li>
              </ul>
              <p className="mt-4 text-sm text-steel">
                Filtres : <code>?theme=slug</code>, <code>?organization=slug</code>.
                Au-delà de 1000 jeux : <code>?async=true</code> puis polling sur{" "}
                <code>/api/v1/export/jobs/&#123;id&#125;</code>.
              </p>
            </Card>
          </section>

          <section id="limits" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Limites &amp; CORS</h2>
            <Card className="mt-4 p-6">
              <ul className="space-y-2 text-sm text-steel">
                <li>Anonyme : 100 requêtes / minute / IP</li>
                <li>Avec clé API : 1000 requêtes / minute</li>
                <li>Headers : X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset</li>
                <li>HTTP 429 + Retry-After si quota dépassé</li>
                <li>Pagination : page (≥1), page_size (1–100)</li>
              </ul>
            </Card>
          </section>

          <section id="changelog" className="mt-12 scroll-mt-8">
            <h2 className="font-display text-2xl text-graphite">Changelog</h2>
            <p className="mt-3 text-sm text-steel">
              Les breaking changes donnent lieu à une nouvelle version (<code>/api/v2/</code>).
              Historique complet :{" "}
              <a
                href="https://github.com/BALLAMOUSSAKEITA/Guinee-Data/blob/main/docs/API_CHANGELOG.md"
                className="text-ember hover:underline"
                target="_blank"
                rel="noopener noreferrer"
              >
                docs/API_CHANGELOG.md
              </a>
            </p>
          </section>
        </div>
      </div>
    </div>
  );
}
