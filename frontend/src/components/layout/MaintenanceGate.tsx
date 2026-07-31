import { getCurrentUser } from "@/lib/api-server";
import { isAdmin } from "@/lib/auth";

async function getMaintenanceStatus(): Promise<{ maintenance_mode: boolean; maintenance_message: string }> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/admin/settings`, { next: { revalidate: 60 } });
  if (!response.ok) return { maintenance_mode: false, maintenance_message: "" };
  const data = await response.json();
  return {
    maintenance_mode: Boolean(data.maintenance_mode),
    maintenance_message: data.maintenance_message ?? "La plateforme est en maintenance.",
  };
}

export async function MaintenanceGate({ children }: { children: React.ReactNode }) {
  const [settings, user] = await Promise.all([getMaintenanceStatus(), getCurrentUser()]);
  if (settings.maintenance_mode && !(user && isAdmin(user))) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center px-4 text-center">
        <h1 className="font-display text-3xl text-graphite">Maintenance en cours</h1>
        <p className="mt-4 max-w-md text-steel">{settings.maintenance_message}</p>
      </div>
    );
  }
  return <>{children}</>;
}
