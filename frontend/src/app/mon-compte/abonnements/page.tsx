import Link from "next/link";
import { redirect } from "next/navigation";
import { SubscriptionsList } from "@/components/notifications/SubscriptionsList";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = {
  title: "Mes abonnements",
};

export default async function AbonnementsPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-2xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/mon-compte" className="hover:text-ember">
            Mon compte
          </Link>
          {" / Abonnements"}
        </nav>
        <h1 className="font-display text-3xl text-graphite">Mes abonnements</h1>
        <p className="mt-2 text-sm text-steel">
          Jeux de données et organisations que vous suivez.
        </p>
        <div className="mt-8">
          <SubscriptionsList />
        </div>
      </div>
    </div>
  );
}
