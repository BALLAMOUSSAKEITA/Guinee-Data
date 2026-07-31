import Link from "next/link";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { API_BASE } from "@/lib/developers-docs";

export const metadata = {
  title: "Quickstart API",
};

export default function QuickstartPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/developers" className="hover:text-ember">
            Développeurs
          </Link>
          {" / Quickstart"}
        </nav>

        <h1 className="font-display text-4xl text-graphite">Quickstart — 5 minutes</h1>
        <p className="mt-4 text-steel">
          De zéro à votre première requête API en quelques étapes.
        </p>

        <Card className="mt-10 p-6">
          <CardTitle>1. Lister les jeux de données (Python)</CardTitle>
          <CardDescription className="mt-2">
            Installez <code>requests</code> puis exécutez :
          </CardDescription>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`pip install requests

import requests

API = "${API_BASE}/api/v1"
response = requests.get(f"{API}/datasets", params={"page": 1, "page_size": 10})
response.raise_for_status()

data = response.json()
print(f"{data['total']} jeux publiés")
for ds in data["items"]:
    print(f"  - {ds['title']} ({ds['slug']})`)}
          </pre>
        </Card>

        <Card className="mt-6 p-6">
          <CardTitle>2. Télécharger un fichier CSV</CardTitle>
          <CardDescription className="mt-2">
            Récupérez le slug depuis la liste, listez les ressources, puis téléchargez :
          </CardDescription>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`slug = "mon-jeu-public"
resources = requests.get(f"{API}/datasets/{slug}/resources").json()
resource_id = resources[0]["id"]

download = requests.get(
    f"{API}/datasets/{slug}/resources/{resource_id}/download",
    allow_redirects=True,
)
open("donnees.csv", "wb").write(download.content)
print("Fichier sauvegardé : donnees.csv")`}
          </pre>
        </Card>

        <Card className="mt-6 p-6">
          <CardTitle>3. Sandbox (staging)</CardTitle>
          <CardDescription className="mt-2">
            Environnement local Docker avec données de démonstration :
          </CardDescription>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`# Démarrer la stack
docker compose up -d

# API : http://localhost:8000/api/v1/datasets
# Compte admin seed : admin@data.gouv.gn / admin123!`}
          </pre>
        </Card>

        <Card variant="ash" className="mt-6 p-6">
          <CardTitle>Étape suivante</CardTitle>
          <CardDescription className="mt-2">
            Générez une clé API pour un quota plus élevé et consultez la documentation complète.
          </CardDescription>
          <div className="mt-4 flex gap-3">
            <Link href="/mon-compte/api" className="text-sm text-ember hover:underline">
              Obtenir une clé API →
            </Link>
            <Link href="/developers" className="text-sm text-ember hover:underline">
              Documentation complète →
            </Link>
          </div>
        </Card>
      </div>
    </div>
  );
}
