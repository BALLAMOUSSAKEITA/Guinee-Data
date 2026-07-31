import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ slug: string; action: string }> },
) {
  const { slug, action } = await params;
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const endpoint = action === "request-changes" ? "request-changes" : action;
  const body = await request.json();
  const payload = action === "reject" ? { reason: body.reason } : body;

  const response = await fetch(`${API_URL}/admin/datasets/${slug}/${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
