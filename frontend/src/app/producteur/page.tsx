import { fetchBackend } from "@/lib/api-server";
import { ProducerDashboard } from "@/lib/producer";
import { ProducerDashboardPanel } from "@/components/producteur/ProducerDashboardPanel";

export const metadata = { title: "Espace producteur" };

export default async function ProducteurDashboardPage() {
  const data = await fetchBackend<ProducerDashboard>("/producteur/dashboard");
  return <ProducerDashboardPanel data={data} />;
}
