import Link from "next/link";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";

export const metadata = {
  title: "SDK Python — Développeurs",
};

export default function DevelopersPythonPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/developers" className="hover:text-ember">
            Développeurs
          </Link>
          {" / SDK Python"}
        </nav>

        <h1 className="font-display text-4xl text-graphite">SDK Python</h1>
        <p className="mt-4 text-lg text-steel">
          Client officiel <code className="text-sm">dataguinee-client</code> pour l&apos;API REST v1.
        </p>

        <Card className="mt-8 p-6">
          <CardTitle>Installation</CardTitle>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
            pip install dataguinee-client
          </pre>
          <CardDescription className="mt-3">
            Depuis les sources :{" "}
            <code className="text-xs">pip install -e sdk/python</code> dans le dépôt GitHub.
          </CardDescription>
        </Card>

        <Card className="mt-6 p-6">
          <CardTitle>Exemple complet</CardTitle>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`from dataguinee import DataguineeClient

client = DataguineeClient("http://localhost:8000/api/v1")

for dataset in client.datasets.search(q="santé", theme="sante"):
    org = dataset.organization.name if dataset.organization else "—"
    print(dataset.title, org)

client.download_resource("mon-jeu", resource_id="UUID", path="./data.csv")
client.close()`}
          </pre>
        </Card>

        <section className="mt-10">
          <h2 className="font-display text-2xl text-graphite">Référence</h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-mist text-left text-steel">
                  <th className="pb-2 pr-4">Méthode</th>
                  <th className="pb-2">Description</th>
                </tr>
              </thead>
              <tbody className="text-steel">
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">DataguineeClient(url, api_key=)</td>
                  <td className="py-2">Constructeur (timeout 30s par défaut)</td>
                </tr>
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">list_datasets(...)</td>
                  <td className="py-2">Page paginée de jeux publiés</td>
                </tr>
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">datasets.search(...)</td>
                  <td className="py-2">Itérateur — pagination automatique</td>
                </tr>
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">get_dataset(slug)</td>
                  <td className="py-2">Métadonnées d&apos;un jeu</td>
                </tr>
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">download_resource(...)</td>
                  <td className="py-2">Télécharge une ressource sur disque</td>
                </tr>
                <tr className="border-b border-mist/50">
                  <td className="py-2 pr-4 font-mono text-xs">list_organizations(...)</td>
                  <td className="py-2">Organisations productrices</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section className="mt-10">
          <h2 className="font-display text-2xl text-graphite">Exceptions</h2>
          <ul className="mt-4 space-y-2 text-sm text-steel">
            <li><code>NotFoundError</code> — HTTP 404</li>
            <li><code>AuthenticationError</code> — HTTP 401/403</li>
            <li><code>RateLimitError</code> — HTTP 429 après retries</li>
            <li><code>DataguineeError</code> — autres erreurs API</li>
          </ul>
          <p className="mt-3 text-sm text-steel">
            Retry automatique sur 429 et 5xx (backoff exponentiel, 3 tentatives).
          </p>
        </section>

        <div className="mt-10 flex flex-wrap gap-3">
          <Link href="/developers/quickstart">
            <Button variant="outline">Quickstart API</Button>
          </Link>
          <a
            href="https://github.com/BALLAMOUSSAKEITA/Guinee-Data/tree/main/sdk/python"
            target="_blank"
            rel="noopener noreferrer"
          >
            <Button variant="ghost">Code source SDK</Button>
          </a>
          <a
            href="https://github.com/BALLAMOUSSAKEITA/Guinee-Data/blob/main/sdk/python/notebooks/quickstart.md"
            target="_blank"
            rel="noopener noreferrer"
          >
            <Button variant="ghost">Notebook exemple</Button>
          </a>
        </div>
      </div>
    </div>
  );
}
