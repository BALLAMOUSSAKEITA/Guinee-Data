export interface Theme {
  id: number;
  name: string;
  slug: string;
  description: string | null;
}

export interface License {
  id: number;
  name: string;
  slug: string;
  url: string | null;
  description: string | null;
}

export interface Resource {
  id: string;
  title: string;
  description: string | null;
  format: string;
  size_bytes: number | null;
  storage_url: string | null;
  external_url: string | null;
  checksum: string | null;
  resource_type: string;
  created_at: string;
  versions?: ResourceVersion[];
}

export interface ResourceVersion {
  id: string;
  version_number: number;
  storage_url: string;
  checksum: string;
  size_bytes: number;
  changelog: string | null;
  created_at: string;
  created_by_name?: string | null;
}

export interface Dataset {
  id: string;
  title: string;
  slug: string;
  description: string;
  keywords: string[];
  license_id: number;
  license_name: string | null;
  organization_id: string;
  organization_name: string | null;
  organization_slug: string | null;
  organization_certified?: boolean;
  theme_ids: number[];
  theme_names: string[];
  temporal_coverage_start: string | null;
  temporal_coverage_end: string | null;
  update_frequency: string | null;
  status: string;
  rejection_reason: string | null;
  submitted_at?: string | null;
  view_count?: number;
  download_count?: number;
  resource_formats?: string[];
  schema?: { columns?: { name: string; type: string }[] } | null;
  data_dictionary?: { field: string; description: string; type: string; example: string }[] | null;
  resources: Resource[];
  quality_score?: number | null;
  quality_badge?: boolean;
  bbox?: number[] | null;
  scheduled_publish_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface DatasetList {
  items: Dataset[];
  total: number;
  page: number;
  page_size: number;
}

export const DATASET_STATUSES: Record<string, string> = {
  draft: "Brouillon",
  pending: "En attente",
  published: "Publié",
  rejected: "Rejeté",
  archived: "Archivé",
};

export const UPDATE_FREQUENCIES = [
  { value: "daily", label: "Quotidienne" },
  { value: "weekly", label: "Hebdomadaire" },
  { value: "monthly", label: "Mensuelle" },
  { value: "quarterly", label: "Trimestrielle" },
  { value: "yearly", label: "Annuelle" },
  { value: "irregular", label: "Irrégulière" },
] as const;

export const RESOURCE_FORMATS = [
  { value: "csv", label: "CSV" },
  { value: "json", label: "JSON" },
  { value: "xlsx", label: "XLSX" },
  { value: "pdf", label: "PDF" },
  { value: "geojson", label: "GeoJSON" },
  { value: "xml", label: "XML" },
  { value: "zip", label: "ZIP" },
] as const;

export function statusLabel(status: string): string {
  return DATASET_STATUSES[status] ?? status;
}

export function formatBytes(bytes: number | null): string {
  if (!bytes) return "—";
  if (bytes < 1024) return `${bytes} o`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} Ko`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} Mo`;
}
