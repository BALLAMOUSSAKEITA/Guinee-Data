import { redirect } from "next/navigation";
import { ProfileForm } from "@/components/auth/ProfileForm";
import { UserContributionsPanel } from "@/components/stats/UserContributionsPanel";
import { fetchBackend, getCurrentUser } from "@/lib/api-server";
import { UserContributions } from "@/lib/stats";

export const metadata = {
  title: "Mon compte",
};

export default async function MonComptePage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  let contributions: UserContributions = { datasets: [], reuses_count: 0, recent_activity: [] };
  try {
    contributions = await fetchBackend<UserContributions>("/users/me/contributions");
  } catch {
    /* utilisateur sans contributions */
  }

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-2xl">
        <ProfileForm user={user} />
        <UserContributionsPanel data={contributions} />
      </div>
    </div>
  );
}
