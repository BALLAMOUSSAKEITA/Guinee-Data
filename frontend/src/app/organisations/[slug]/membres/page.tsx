import Link from "next/link";
import { notFound } from "next/navigation";
import { MembersPanel } from "@/components/organizations/MembersPanel";
import { fetchBackend } from "@/lib/api-server";
import { Organization, OrgMember } from "@/lib/organizations";

export const metadata = { title: "Membres de l'organisation" };

async function getOrganization(slug: string): Promise<Organization | null> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/organizations/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

async function getMembers(orgId: string): Promise<OrgMember[]> {
  try {
    return await fetchBackend<OrgMember[]>(`/organizations/${orgId}/members`);
  } catch {
    return [];
  }
}

export default async function MembresPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const org = await getOrganization(slug);
  if (!org) notFound();

  const members = await getMembers(org.id);

  return (
    <div className="mx-auto max-w-3xl px-4 py-12 sm:px-6 lg:px-8">
      <Link href={`/organisations/${slug}`} className="text-sm text-ember hover:underline">
        ← {org.name}
      </Link>
      <h1 className="mt-4 font-display text-3xl text-graphite">Membres</h1>
      <div className="mt-8">
        <MembersPanel orgId={org.id} initialMembers={members} />
      </div>
    </div>
  );
}
