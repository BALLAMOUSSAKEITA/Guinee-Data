export interface ReportItem {
  id: string;
  report_type: string;
  target_type: string;
  target_id: string;
  description: string;
  status: string;
  auto_flagged: boolean;
  assigned_to: string | null;
  resolution_note: string | null;
  created_at: string;
  resolved_at: string | null;
  reporter_email: string | null;
}

export interface FlaggedComment {
  id: string;
  content: string;
  status: string;
  created_at: string;
  author_email: string | null;
  dataset_id: string | null;
  reuse_id: string | null;
}

export interface ModerationQueue {
  reports: ReportItem[];
  flagged_comments: FlaggedComment[];
  pending_datasets: { slug: string; title: string; submitted_at: string | null }[];
  pending_reuses: { slug: string; title: string; submitted_at: string | null }[];
}

export interface AuditLogEntry {
  id: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details: Record<string, unknown> | null;
  ip_address: string | null;
  created_at: string;
  user_email: string | null;
}

export interface AuditLogList {
  items: AuditLogEntry[];
  total: number;
  page: number;
  page_size: number;
}

export interface PermissionsMatrix {
  roles: string[];
  permissions: string[];
  matrix: Record<string, string[]>;
}

export const REPORT_TYPE_LABELS: Record<string, string> = {
  qualite_donnees: "Qualité des données",
  erreur_metadonnees: "Erreur métadonnées",
  lien_casse: "Lien cassé",
  contenu_inapproprie: "Contenu inapproprié",
  autre: "Autre",
};
