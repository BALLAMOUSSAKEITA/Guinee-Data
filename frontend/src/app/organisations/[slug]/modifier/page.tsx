import Link from "next/link";
import { notFound } from "next/navigation";
import { OrganizationEditForm } from "@/components/organizations/OrganizationEditForm";
import { Organization } from "@/lib/organizations";

export const metadata = { title: "Modifier l'organisation" };

async function getOrganization(slug: string): Promise<Organization | null> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/organizations/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

export default async function ModifierOrganisationPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const org = await getOrganization(slug);
  if (!org) notFound();

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <Link href={`/organisations/${slug}`} className="mb-6 inline-block text-sm text-ember hover:underline">
        ← Retour à {org.name}
      </Link>
      <OrganizationEditForm organization={org} />
    </div>
  );
}
