import Link from "next/link";
import { Suspense } from "react";
import { OrganizationList } from "@/lib/organizations";
import { OrganizationCard } from "@/components/organizations/OrganizationCard";
import { OrganizationFilters } from "@/components/organizations/OrganizationFilters";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";

export const metadata = { title: "Organisations" };

const PAGE_SIZE = 12;

async function getOrganizations(
  q?: string,
  orgType?: string,
  page = 1,
): Promise<OrganizationList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(PAGE_SIZE),
  });
  if (q) params.set("q", q);
  if (orgType) params.set("org_type", orgType);

  const response = await fetch(`${base}/organizations?${params}`, { cache: "no-store" });
  if (!response.ok) {
    return { items: [], total: 0, page: 1, page_size: PAGE_SIZE };
  }
  return response.json();
}

export default async function OrganisationsPage({
  searchParams,
}: {
  searchParams: Promise<{ q?: string; org_type?: string; page?: string }>;
}) {
  const params = await searchParams;
  const q = params.q?.trim() ?? "";
  const orgType = params.org_type ?? "";
  const page = Math.max(1, Number(params.page) || 1);
  const data = await getOrganizations(q || undefined, orgType || undefined, page);

  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <Badge variant="ember">Producteurs</Badge>
          <h1 className="mt-3 font-display text-4xl text-graphite">Organisations</h1>
          <p className="mt-2 text-steel">
            {data.total} organisation{data.total > 1 ? "s" : ""} productrice
            {data.total > 1 ? "s" : ""} de données publiques
          </p>
        </div>
        <Link href="/organisations/nouvelle">
          <Button>Nouvelle organisation</Button>
        </Link>
      </div>

      <Suspense fallback={null}>
        <OrganizationFilters
          initialQ={q}
          initialType={orgType}
          initialPage={page}
          total={data.total}
          pageSize={PAGE_SIZE}
        />
      </Suspense>

      {data.items.length === 0 ? (
        <p className="text-steel">
          {q || orgType
            ? "Aucune organisation ne correspond à votre recherche."
            : "Aucune organisation enregistrée pour le moment."}
        </p>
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
