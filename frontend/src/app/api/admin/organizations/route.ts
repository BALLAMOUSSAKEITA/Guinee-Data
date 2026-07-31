import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function GET(request: NextRequest) {
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const { searchParams } = new URL(request.url);
  const response = await fetch(`${API_URL}/admin/organizations?${searchParams}`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
