export interface GlobalStats {
  kpis: {
    datasets: number;
    organizations: number;
    reuses: number;
    downloads: number;
    views: number;
    estimated_visitors: number;
  };
  publications_by_month: { month: string; count: number }[];
  top_datasets: { title: string; slug: string; downloads: number; views: number }[];
  themes_distribution: { name: string; slug: string; count: number }[];
}

export interface OrgStats {
  organization_name: string;
  organization_slug: string;
  metrics: {
    published: number;
    total_views: number;
    total_downloads: number;
    published_change_pct: number | null;
    views_change_pct: number | null;
    downloads_change_pct: number | null;
  };
  popular_dataset: { title: string; slug: string; downloads: number; views: number } | null;
  downloads_chart: { date: string; count: number }[];
}

export interface UserContributions {
  datasets: {
    title: string;
    slug: string;
    status: string;
    view_count: number;
    download_count: number;
    organization_name: string;
  }[];
  reuses_count: number;
  recent_activity: {
    action: string;
    dataset_title: string;
    dataset_slug: string;
    created_at: string;
  }[];
}
