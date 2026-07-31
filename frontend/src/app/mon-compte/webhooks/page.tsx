import Link from "next/link";
import { redirect } from "next/navigation";
import { WebhooksPanel } from "@/components/account/WebhooksPanel";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = { title: "Webhooks" };

export default async function WebhooksPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-2xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/mon-compte" className="hover:text-ember">Mon compte</Link>
          {" / Webhooks"}
        </nav>
        <h1 className="font-display text-3xl text-graphite">Webhooks</h1>
        <p className="mt-2 text-sm text-steel">
          Notifications HTTP pour synchroniser vos applications avec le catalogue.
        </p>
        <div className="mt-8">
          <WebhooksPanel />
        </div>
      </div>
    </div>
  );
}
