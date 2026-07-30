import { redirect } from "next/navigation";
import { ProfileForm } from "@/components/auth/ProfileForm";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = {
  title: "Mon compte",
};

export default async function MonComptePage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <ProfileForm user={user} />
    </div>
  );
}
