import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

type RouteContext = { params: Promise<{ commentId: string }> };

export async function PATCH(request: NextRequest, context: RouteContext) {
  const { commentId } = await context.params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const body = await request.json();
  const response = await fetch(`${API_URL}/admin/comments/${commentId}/moderate`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  if (response.status === 204) return new NextResponse(null, { status: 204 });
  return NextResponse.json(await response.json(), { status: response.status });
}
