import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

type RouteContext = { params: Promise<{ slug: string; action: string }> };

export async function POST(_request: NextRequest, context: RouteContext) {
  const { slug, action } = await context.params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });

  const path = action === "approve" ? "approve" : "reject";
  const init: RequestInit = {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  };
  if (action === "reject") {
    const body = await _request.json();
    init.headers = { ...init.headers, "Content-Type": "application/json" };
    init.body = JSON.stringify(body);
  }

  const response = await fetch(`${API_URL}/admin/reuses/${slug}/${path}`, init);
  return NextResponse.json(await response.json(), { status: response.status });
}
