import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { AUTH_COOKIES, AuthUser, TokenPair } from "@/lib/auth";
import { API_URL, clearAuthCookies, setAuthCookies } from "@/lib/auth-route";

export async function GET() {
  const cookieStore = await cookies();
  const accessToken = cookieStore.get(AUTH_COOKIES.access)?.value;

  if (!accessToken) {
    return NextResponse.json(null);
  }

  let response = await fetch(`${API_URL}/users/me`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });

  if (response.status === 401) {
    const refreshToken = cookieStore.get(AUTH_COOKIES.refresh)?.value;
    if (!refreshToken) {
      return NextResponse.json(null);
    }

    const refreshResponse = await fetch(`${API_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    if (!refreshResponse.ok) {
      const res = NextResponse.json(null);
      clearAuthCookies(res);
      return res;
    }

    const tokens = (await refreshResponse.json()) as TokenPair;
    response = await fetch(`${API_URL}/users/me`, {
      headers: { Authorization: `Bearer ${tokens.access_token}` },
      cache: "no-store",
    });

    if (!response.ok) {
      return NextResponse.json(null);
    }

    const user = (await response.json()) as AuthUser;
    const res = NextResponse.json(user);
    setAuthCookies(res, tokens);
    return res;
  }

  if (!response.ok) {
    return NextResponse.json(null);
  }

  return NextResponse.json(await response.json());
}
