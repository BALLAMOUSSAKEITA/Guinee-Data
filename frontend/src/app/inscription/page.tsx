import { RegisterForm } from "@/components/auth/RegisterForm";

export const metadata = {
  title: "Inscription",
};

export default function InscriptionPage() {
  return (
    <div className="px-4 py-16 sm:px-6 lg:px-8">
      <RegisterForm />
    </div>
  );
}
