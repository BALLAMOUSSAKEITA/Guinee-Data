export interface CommentAuthor {
  id: string;
  email: string;
  first_name: string | null;
  last_name: string | null;
}

export interface Comment {
  id: string;
  content: string;
  status: string;
  is_solution: boolean;
  created_at: string;
  author: CommentAuthor;
  replies: Comment[];
}

export interface CommentList {
  items: Comment[];
  total: number;
  page: number;
  page_size: number;
}

export type ReportType =
  | "qualite_donnees"
  | "erreur_metadonnees"
  | "lien_casse"
  | "contenu_inapproprie"
  | "autre";

export type ReportTargetType = "dataset" | "reuse" | "comment";

export const REPORT_TYPES: { value: ReportType; label: string }[] = [
  { value: "qualite_donnees", label: "Qualité des données" },
  { value: "erreur_metadonnees", label: "Erreur de métadonnées" },
  { value: "lien_casse", label: "Lien cassé" },
  { value: "contenu_inapproprie", label: "Contenu inapproprié" },
  { value: "autre", label: "Autre" },
];

export function authorDisplayName(author: CommentAuthor): string {
  const name = [author.first_name, author.last_name].filter(Boolean).join(" ");
  return name || author.email.split("@")[0];
}
