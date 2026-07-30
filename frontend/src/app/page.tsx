import Link from "next/link";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { api } from "@/lib/api";

async function getApiStatus() {
  try {
    return await api.getHealth();
  } catch {
    return null;
  }
}

export default async function HomePage() {
  const health = await getApiStatus();

  return (
    <div>
      {/* Hero */}
      <section className="border-b border-mist bg-canvas px-4 py-20 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl">
          <Badge variant="ember" className="mb-6">
            République de Guinée
          </Badge>
          <h1 className="font-display text-4xl leading-tight text-graphite sm:text-5xl lg:text-6xl">
            La plateforme des{" "}
            <span className="text-ember">données publiques</span>
          </h1>
          <p className="mt-6 max-w-2xl text-lg text-steel">
            Découvrez, téléchargez et réutilisez les données produites par les
            administrations guinéennes. Transparence, innovation et développement.
          </p>

          <div className="mt-10 flex max-w-xl flex-col gap-3 sm:flex-row">
            <Input placeholder="Rechercher un jeu de données…" className="flex-1" />
            <Link href="/donnees">
              <Button size="lg" className="w-full sm:w-auto">
                Explorer
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Compteurs */}
      <section className="bg-ash px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-7xl gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: "Jeux de données", value: "—" },
            { label: "Organisations", value: "—" },
            { label: "Téléchargements", value: "—" },
            { label: "Réutilisations", value: "—" },
          ].map((stat) => (
            <Card key={stat.label} variant="default">
              <p className="font-display text-3xl text-ember">{stat.value}</p>
              <CardDescription className="mt-1">{stat.label}</CardDescription>
            </Card>
          ))}
        </div>
      </section>

      {/* Statut API + CTA */}
      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-7xl gap-8 lg:grid-cols-2">
          <Card>
            <CardTitle>Derniers jeux publiés</CardTitle>
            <CardDescription>
              Le catalogue sera disponible dès le Sprint 5. En attendant, explorez le
              design system et vérifiez la connexion à l&apos;API.
            </CardDescription>
            <Link href="/design-system" className="mt-4 inline-block">
              <Button variant="outline">Voir le design system</Button>
            </Link>
          </Card>

          <Card variant="ash">
            <CardTitle>Statut de l&apos;API</CardTitle>
            {health ? (
              <div className="mt-4 space-y-2 text-sm">
                <p>
                  Statut :{" "}
                  <Badge variant={health.status === "ok" ? "ember" : "outline"}>
                    {health.status}
                  </Badge>
                </p>
                <p className="text-steel">Version : {health.version}</p>
                <ul className="space-y-1 text-slate">
                  {Object.entries(health.services).map(([service, status]) => (
                    <li key={service}>
                      {service} : {status}
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <CardDescription className="mt-4">
                API non disponible. Lancez{" "}
                <code className="text-graphite">docker compose up</code> pour démarrer
                les services.
              </CardDescription>
            )}
          </Card>
        </div>
      </section>
    </div>
  );
}
