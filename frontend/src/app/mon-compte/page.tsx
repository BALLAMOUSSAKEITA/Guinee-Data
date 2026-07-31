import Link from "next/link";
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
        <nav className="mb-6 flex flex-wrap gap-4 text-sm">
          <Link href="/mon-compte/notifications" className="text-ember hover:underline">
            Notifications
          </Link>
          <Link href="/mon-compte/abonnements" className="text-ember hover:underline">
            Abonnements
          </Link>
          <Link href="/mon-compte/api" className="text-ember hover:underline">
            Clés API
          </Link>
          <Link href="/mon-compte/webhooks" className="text-ember hover:underline">
            Webhooks
          </Link>
        </nav>
        <ProfileForm user={user} />
        <UserContributionsPanel data={contributions} />
      </div>
    </div>
  );

}
