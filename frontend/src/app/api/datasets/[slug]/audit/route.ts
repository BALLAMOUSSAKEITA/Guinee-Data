import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ slug: string }> },
) {
  const { slug } = await params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }
  const response = await fetch(`${API_URL}/datasets/${slug}/audit`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
