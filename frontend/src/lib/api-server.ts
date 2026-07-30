import { cookies } from "next/headers";
import { AUTH_COOKIES, AuthUser } from "./auth";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function getAccessToken(): Promise<string | undefined> {
  const cookieStore = await cookies();
  return cookieStore.get(AUTH_COOKIES.access)?.value;
}

export async function fetchBackend<T>(
  path: string,
  options: RequestInit & { body?: unknown } = {},
): Promise<T> {
  const token = await getAccessToken();
  const { body, headers, ...rest } = options;

  const response = await fetch(`${API_URL}${path}`, {
    ...rest,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });

  const contentType = response.headers.get("content-type");
  const data = contentType?.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      typeof data === "object" && data !== null && "detail" in data
        ? String((data as { detail: unknown }).detail)
        : `Erreur API ${response.status}`;
    throw new Error(message);
  }

  return data as T;
}

export async function getCurrentUser(): Promise<AuthUser | null> {
  try {
    return await fetchBackend<AuthUser>("/users/me");
  } catch {
    return null;
  }
}
