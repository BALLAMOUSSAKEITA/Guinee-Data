import { Suspense } from "react";
import { LoginForm } from "@/components/auth/LoginForm";

export const metadata = {
  title: "Connexion",
};

export default function ConnexionPage() {
  return (
    <div className="px-4 py-16 sm:px-6 lg:px-8">
      <Suspense>
        <LoginForm />
      </Suspense>
    </div>
  );
}
