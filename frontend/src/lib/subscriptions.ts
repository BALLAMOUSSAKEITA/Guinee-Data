export type SubscriptionTargetType = "dataset" | "organization";

export interface Subscription {
  id: string;
  target_type: SubscriptionTargetType;
  target_id: string;
  target_name: string | null;
  target_slug: string | null;
  created_at: string;
}

export interface SubscriptionCheck {
  subscribed: boolean;
  subscription_id: string | null;
}

export function subscriptionLink(sub: Subscription): string {
  if (sub.target_type === "dataset" && sub.target_slug) {
    return `/donnees/${sub.target_slug}`;
  }
  if (sub.target_type === "organization" && sub.target_slug) {
    return `/organisations/${sub.target_slug}`;
  }
  return "#";
}

export function subscriptionTypeLabel(type: SubscriptionTargetType): string {
  return type === "dataset" ? "Jeu de données" : "Organisation";
}
