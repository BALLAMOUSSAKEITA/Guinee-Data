import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function POST(
  _request: NextRequest,
  { params }: { params: Promise<{ slug: string; action: string }> },
) {
  const { slug, action } = await params;
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const body = action === "reject" ? await _request.json() : undefined;
  const response = await fetch(`${API_URL}/admin/datasets/${slug}/${action}`, {
    method: "POST",
    headers: {
      ...(body ? { "Content-Type": "application/json" } : {}),
      Authorization: `Bearer ${token}`,
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
