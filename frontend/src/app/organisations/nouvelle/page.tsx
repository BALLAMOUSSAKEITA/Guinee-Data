import { OrganizationForm } from "@/components/organizations/OrganizationForm";

export const metadata = { title: "Nouvelle organisation" };

export default function NouvelleOrganisationPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <OrganizationForm />
    </div>
  );
}
