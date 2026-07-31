import Link from "next/link";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

export const metadata = {
  title: "Développeurs",
};

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function DevelopersPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <h1 className="font-display text-4xl text-graphite">API développeurs</h1>
        <p className="mt-4 text-lg text-steel">
          Intégrez le catalogue open data de la Guinée dans vos applications via l&apos;API REST v1.
        </p>

        <div className="mt-10 grid gap-6 sm:grid-cols-2">
          <Card className="p-6">
            <CardTitle>Documentation</CardTitle>
            <CardDescription className="mt-3">
              Spécification OpenAPI 3, exemples et schémas de réponse.
            </CardDescription>
            <a href={`${API_BASE}/api/v1/docs`} target="_blank" rel="noopener noreferrer">
              <Button variant="primary" className="mt-4">
                Swagger UI
              </Button>
            </a>
          </Card>

          <Card className="p-6">
            <CardTitle>Clés API</CardTitle>
            <CardDescription className="mt-3">
              100 req/min en anonyme, 1000 req/min avec une clé API personnelle.
            </CardDescription>
            <Link href="/mon-compte/api">
              <Button variant="outline" className="mt-4">
                Gérer mes clés
              </Button>
            </Link>
          </Card>
        </div>

        <Card className="mt-8 p-6">
          <CardTitle>Démarrage rapide</CardTitle>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`# Lister les jeux publiés
curl "${API_BASE}/api/v1/datasets?page=1&page_size=20"

# Détail avec métadonnées DCAT
curl "${API_BASE}/api/v1/datasets/mon-jeu?format=dcat"

# Avec clé API
curl -H "Authorization: Bearer dg_live_VOTRE_CLE" \\
  "${API_BASE}/api/v1/datasets"`}
          </pre>
        </Card>

        <p className="mt-6 text-sm text-steel">
          Consultez le{" "}
          <a
            href="https://github.com/BALLAMOUSSAKEITA/Guinee-Data/blob/main/docs/API_CHANGELOG.md"
            className="text-ember hover:underline"
            target="_blank"
            rel="noopener noreferrer"
          >
            changelog API
          </a>{" "}
          pour le versioning et les évolutions.
        </p>
      </div>
    </div>
  );
}
