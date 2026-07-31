export interface Organization {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  logo_url: string | null;
  website: string | null;
  org_type: string | null;
  status: string;
  certified?: boolean;
  certified_at?: string | null;
  dataset_count: number;
  member_count: number;
  created_at: string;
  updated_at: string;
}

export interface OrganizationList {
  items: Organization[];
  total: number;
  page: number;
  page_size: number;
}

export interface OrgMember {
  user_id: string;
  email: string;
  first_name: string | null;
  last_name: string | null;
  role: string;
}

export const ORG_TYPES = [
  { value: "ministere", label: "Ministère" },
  { value: "agence", label: "Agence" },
  { value: "collectivite", label: "Collectivité" },
  { value: "autre", label: "Autre" },
] as const;

export function orgTypeLabel(value: string | null): string {
  return ORG_TYPES.find((t) => t.value === value)?.label ?? value ?? "—";
}
