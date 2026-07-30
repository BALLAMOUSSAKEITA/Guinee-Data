"use client";

import Link from "next/link";
import { Organization, orgTypeLabel } from "@/lib/organizations";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

interface OrganizationCardProps {
  organization: Organization;
}

export function OrganizationCard({ organization }: OrganizationCardProps) {
  return (
    <Link href={`/organisations/${organization.slug}`}>
      <Card className="h-full transition-colors hover:border-ember">
        <div className="flex items-start gap-4">
          {organization.logo_url ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={organization.logo_url}
              alt={organization.name}
              className="h-12 w-12 object-contain"
            />
          ) : (
            <div className="flex h-12 w-12 items-center justify-center bg-ash font-display text-lg text-steel">
              {organization.name.charAt(0)}
            </div>
          )}
          <div className="flex-1">
            <CardTitle>{organization.name}</CardTitle>
            <CardDescription className="line-clamp-2">
              {organization.description ?? "Aucune description"}
            </CardDescription>
            <div className="mt-3 flex flex-wrap gap-2">
              <Badge variant="ember">{orgTypeLabel(organization.org_type)}</Badge>
              <Badge variant="outline">{organization.dataset_count} jeux</Badge>
            </div>
          </div>
        </div>
      </Card>
    </Link>
  );
}
