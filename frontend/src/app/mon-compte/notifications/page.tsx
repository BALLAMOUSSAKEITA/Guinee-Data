import Link from "next/link";
import { redirect } from "next/navigation";
import { NotificationsList } from "@/components/notifications/NotificationsList";
import { NotificationPreferencesForm } from "@/components/notifications/NotificationPreferencesForm";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = {
  title: "Notifications",
};

export default async function NotificationsPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-2xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/mon-compte" className="hover:text-ember">
            Mon compte
          </Link>
          {" / Notifications"}
        </nav>
        <h1 className="font-display text-3xl text-graphite">Notifications</h1>
        <div className="mt-8">
          <NotificationsList />
        </div>
        <NotificationPreferencesForm />
      </div>
    </div>
  );
}
