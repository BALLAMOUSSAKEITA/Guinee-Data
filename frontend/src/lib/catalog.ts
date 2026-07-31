export interface CatalogFacets {
  themes: { id: number; name: string; slug: string; count: number }[];
  formats: { format: string; count: number }[];
}

export interface CatalogStats {
  datasets: number;
  organizations: number;
  downloads: number;
  views: number;
}
