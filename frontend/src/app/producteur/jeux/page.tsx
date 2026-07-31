import { fetchBackend } from "@/lib/api-server";
import { DatasetList } from "@/lib/datasets";
import { ProducerDatasetsPanel } from "@/components/datasets/ProducerDatasetsPanel";

export const metadata = { title: "Mes jeux de données" };

export default async function ProducteurJeuxPage() {
  const data = await fetchBackend<DatasetList>("/datasets?scope=mine&page_size=50");
  return <ProducerDatasetsPanel initialData={data} />;
}
