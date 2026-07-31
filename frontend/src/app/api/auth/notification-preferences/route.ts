import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function GET() {
  const token = await getToken();
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });

  const response = await fetch(`${API_URL}/users/me/notification-preferences`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}

export async function PATCH(request: NextRequest) {
  const token = await getToken();
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });

  const body = await request.json();
  const response = await fetch(`${API_URL}/users/me/notification-preferences`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
