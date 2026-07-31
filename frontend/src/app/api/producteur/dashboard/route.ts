import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

export async function GET() {
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }
  const response = await fetch(`${API_URL}/producteur/dashboard`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
