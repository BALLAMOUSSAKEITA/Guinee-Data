import { redirect } from "next/navigation";
import { ReuseForm } from "@/components/reuses/ReuseForm";
import { getCurrentUser } from "@/lib/api-server";

export const metadata = { title: "Nouvelle réutilisation" };

export default async function NouvelleReutilisationPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/connexion");

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <ReuseForm />
    </div>
  );
}
