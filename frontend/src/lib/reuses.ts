export type ReuseType = "application" | "visualisation" | "analyse" | "autre";

export interface Reuse {
  id: string;
  title: string;
  slug: string;
  description: string;
  url: string;
  image_url: string | null;
  reuse_type: ReuseType;
  status: string;
  rejection_reason?: string | null;
  submitted_at?: string | null;
  created_at: string;
  updated_at: string;
  author?: {
    id: string;
    email: string;
    first_name: string | null;
    last_name: string | null;
  } | null;
  datasets: { id: string; title: string; slug: string }[];
  like_count?: number;
  liked_by_user?: boolean;
}

export interface ReuseList {
  items: Reuse[];
  total: number;
  page: number;
  page_size: number;
}

export const REUSE_TYPES: { value: ReuseType; label: string }[] = [
  { value: "application", label: "Application" },
  { value: "visualisation", label: "Visualisation" },
  { value: "analyse", label: "Analyse" },
  { value: "autre", label: "Autre" },
];

export function reuseTypeLabel(type: string): string {
  return REUSE_TYPES.find((t) => t.value === type)?.label ?? type;
}

export function reuseStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    draft: "Brouillon",
    pending: "En attente",
    published: "Publié",
    rejected: "Rejeté",
  };
  return labels[status] ?? status;
}

export function authorName(reuse: Reuse): string {
  if (!reuse.author) return "Anonyme";
  const name = [reuse.author.first_name, reuse.author.last_name].filter(Boolean).join(" ");
  return name || reuse.author.email.split("@")[0];
}
