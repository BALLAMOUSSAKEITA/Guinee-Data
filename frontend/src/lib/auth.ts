export const AUTH_COOKIES = {
  access: "dg_access_token",
  refresh: "dg_refresh_token",
} as const;

export const ACCESS_MAX_AGE = 30 * 60; // 30 min
export const REFRESH_MAX_AGE = 7 * 24 * 60 * 60; // 7 days

export interface AuthUser {
  id: string;
  email: string;
  first_name: string | null;
  last_name: string | null;
  is_active: boolean;
  roles: string[];
  created_at: string;
  updated_at: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export function isAdmin(user: AuthUser | null): boolean {
  return user?.roles.includes("admin") ?? false;
}

export function displayName(user: AuthUser | null): string {
  if (!user) return "";
  if (user.first_name || user.last_name) {
    return [user.first_name, user.last_name].filter(Boolean).join(" ");
  }
  return user.email.split("@")[0];
}
