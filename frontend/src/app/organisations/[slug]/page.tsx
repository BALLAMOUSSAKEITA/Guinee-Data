import Link from "next/link";
import { notFound } from "next/navigation";
import { Organization, orgTypeLabel } from "@/lib/organizations";
import { getCurrentUser } from "@/lib/api-server";
import { CertifiedBadge } from "@/components/organizations/CertifiedBadge";
import { SubscribeButton } from "@/components/subscriptions/SubscribeButton";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return { title: slug };
}

async function getOrganization(slug: string): Promise<Organization | null> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/organizations/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

export default async function OrganisationDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const org = await getOrganization(slug);
  if (!org) notFound();
  const user = await getCurrentUser();

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-wrap items-start gap-6">
        {org.logo_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={org.logo_url} alt={org.name} className="h-20 w-20 object-contain" />
        ) : (
          <div className="flex h-20 w-20 items-center justify-center bg-ash font-display text-2xl text-steel">
            {org.name.charAt(0)}
          </div>
        )}
        <div className="flex-1">
          <h1 className="font-display text-4xl text-graphite">{org.name}</h1>
          <div className="mt-3 flex flex-wrap gap-2">
            <Badge variant="ember">{orgTypeLabel(org.org_type)}</Badge>
            {org.certified && <CertifiedBadge />}
            <Badge variant="outline">{org.dataset_count} jeux de données</Badge>
            <Badge variant="outline">{org.member_count} membres</Badge>
          </div>
          {user && (
            <div className="mt-4">
              <SubscribeButton targetType="organization" targetId={org.id} loggedIn />
            </div>
          )}
          {org.website && (
            <a
              href={org.website}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-3 inline-block text-sm text-ember hover:underline"
            >
              {org.website}
            </a>
          )}
        </div>
      </div>

      <Card className="mb-8">
        <CardTitle>À propos</CardTitle>
        <CardDescription className="mt-3 text-base leading-relaxed text-steel">
          {org.description ?? "Aucune description disponible."}
        </CardDescription>
      </Card>

      <Card variant="ash">
        <CardTitle>Jeux de données</CardTitle>
        <CardDescription className="mt-2">
          Les jeux de données publiés par cette organisation apparaîtront ici (Sprint 3).
        </CardDescription>
      </Card>

      <div className="mt-8 flex flex-wrap gap-3">
        {user && (
          <>
            <Link href={`/organisations/${org.slug}/modifier`}>
              <Button variant="outline">Modifier</Button>
            </Link>
            <Link href={`/organisations/${org.slug}/membres`}>
              <Button variant="outline">Gérer les membres</Button>
            </Link>
            <Link href={`/organisations/${org.slug}/statistiques`}>
              <Button variant="outline">Statistiques</Button>
            </Link>
          </>
        )}
      </div>
    </div>
  );
}
