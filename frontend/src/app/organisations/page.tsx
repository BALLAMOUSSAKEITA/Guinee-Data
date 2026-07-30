import Link from "next/link";
import { OrganizationList } from "@/lib/organizations";
import { OrganizationCard } from "@/components/organizations/OrganizationCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";

export const metadata = { title: "Organisations" };

async function getOrganizations(): Promise<OrganizationList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/organizations`, { cache: "no-store" });
  if (!response.ok) {
    return { items: [], total: 0, page: 1, page_size: 20 };
  }
  return response.json();
}

export default async function OrganisationsPage() {
  const data = await getOrganizations();

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <Badge variant="ember">Producteurs</Badge>
          <h1 className="mt-3 font-display text-4xl text-graphite">Organisations</h1>
          <p className="mt-2 text-steel">
            {data.total} organisation{data.total > 1 ? "s" : ""} productrice{data.total > 1 ? "s" : ""} de
            données publiques
          </p>
        </div>
        <Link href="/organisations/nouvelle">
          <Button>Nouvelle organisation</Button>
        </Link>
      </div>

      {data.items.length === 0 ? (
        <p className="text-steel">Aucune organisation enregistrée pour le moment.</p>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {data.items.map((org) => (
            <OrganizationCard key={org.id} organization={org} />
          ))}
        </div>
      )}
    </div>
  );
}
