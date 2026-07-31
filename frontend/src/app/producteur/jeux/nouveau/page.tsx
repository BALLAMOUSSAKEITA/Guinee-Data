import { fetchBackend } from "@/lib/api-server";
import { License, Theme } from "@/lib/datasets";
import { OrganizationList } from "@/lib/organizations";
import { DatasetCreateWizard } from "@/components/datasets/DatasetCreateWizard";

export const metadata = { title: "Nouveau jeu de données" };

export default async function NouveauJeuPage() {
  const [themes, licenses, orgs] = await Promise.all([
    fetchBackend<Theme[]>("/themes"),
    fetchBackend<License[]>("/licenses"),
    fetchBackend<OrganizationList>("/organizations?page_size=100"),
  ]);

  return (
    <DatasetCreateWizard
      themes={themes}
      licenses={licenses}
      organizations={orgs.items}
    />
  );
}
