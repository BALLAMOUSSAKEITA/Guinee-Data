import Link from "next/link";
import { redirect } from "next/navigation";
import { ApiKeysPanel } from "@/components/account/ApiKeysPanel";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = {
  title: "Clés API",
};

export default async function ApiKeysPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  const apiDocsUrl = `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/docs`;

  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-2xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/mon-compte" className="hover:text-ember">
            Mon compte
          </Link>
          {" / Clés API"}
        </nav>
        <h1 className="font-display text-3xl text-graphite">Clés API</h1>
        <p className="mt-2 text-sm text-steel">
          Accédez à l&apos;API publique avec un quota élevé.{" "}
          <a href={apiDocsUrl} target="_blank" rel="noopener noreferrer" className="text-ember hover:underline">
            Documentation OpenAPI
          </a>
        </p>
        <div className="mt-8">
          <ApiKeysPanel />
        </div>
      </div>
    </div>
  );
}
