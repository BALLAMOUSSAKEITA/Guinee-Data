export interface Webhook {
  id: string;
  url: string;
  secret_prefix: string;
  events: string[];
  active: boolean;
  created_at: string;
}

export interface WebhookCreated extends Webhook {
  secret: string;
}

export interface WebhookDelivery {
  id: string;
  event: string;
  status: string;
  response_code: number | null;
  attempts: number;
  created_at: string;
  delivered_at: string | null;
}

export const WEBHOOK_EVENTS = [
  { value: "dataset.published", label: "Jeu publié" },
  { value: "dataset.updated", label: "Jeu mis à jour" },
  { value: "resource.updated", label: "Ressource mise à jour" },
];
