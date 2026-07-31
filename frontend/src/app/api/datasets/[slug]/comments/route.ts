import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

type RouteContext = { params: Promise<{ slug: string }> };

export async function GET(_request: NextRequest, context: RouteContext) {
  const { slug } = await context.params;
  const sort = _request.nextUrl.searchParams.get("sort") ?? "date";
  const page = _request.nextUrl.searchParams.get("page") ?? "1";
  const response = await fetch(
    `${API_URL}/datasets/${slug}/comments?page=${page}&sort=${sort}`,
    { cache: "no-store" },
  );
  return NextResponse.json(await response.json(), { status: response.status });
}

export async function POST(request: NextRequest, context: RouteContext) {
  const { slug } = await context.params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const body = await request.json();
  const response = await fetch(`${API_URL}/datasets/${slug}/comments`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  return NextResponse.json(await response.json(), { status: response.status });
}
