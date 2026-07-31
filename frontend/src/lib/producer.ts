import { Dataset } from "@/lib/datasets";

export interface ProducerDashboard {
  stats: {
    published: number;
    pending: number;
    draft: number;
    total_views: number;
    total_downloads: number;
  };
  downloads_chart: { date: string; count: number }[];
  recent_datasets: Dataset[];
}
