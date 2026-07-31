export interface Notification {
  id: string;
  notification_type: string;
  title: string;
  message: string;
  link: string | null;
  read: boolean;
  created_at: string;
}

export interface NotificationList {
  items: Notification[];
  total: number;
  unread_count: number;
  page: number;
  page_size: number;
}

export type NotificationPrefs = Record<string, { in_app: boolean; email: boolean }>;

export const NOTIFICATION_TYPE_LABELS: Record<string, string> = {
  dataset_updated: "Mise à jour de jeu",
  dataset_published: "Jeu publié",
  new_comment: "Réponse à un commentaire",
  report_resolved: "Signalement résolu",
  organization_new_dataset: "Nouveau jeu (organisation)",
  dataset_approved: "Jeu approuvé",
  dataset_rejected: "Jeu rejeté",
};

export function formatNotificationDate(iso: string): string {
  return new Date(iso).toLocaleDateString("fr-FR", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
