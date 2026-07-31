import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

type RouteContext = { params: Promise<{ orgId: string }> };

export async function POST(_request: Request, context: RouteContext) {
  const { orgId } = await context.params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const response = await fetch(`${API_URL}/admin/organizations/${orgId}/certify`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
  return NextResponse.json(await response.json(), { status: response.status });
}
