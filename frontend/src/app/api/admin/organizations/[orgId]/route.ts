import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function PATCH(
  request: NextRequest,
  { params }: { params: Promise<{ orgId: string }> },
) {
  const { orgId } = await params;
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const body = await request.json();
  const response = await fetch(`${API_URL}/admin/organizations/${orgId}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}

export async function DELETE(
  _request: NextRequest,
  { params }: { params: Promise<{ orgId: string }> },
) {
  const { orgId } = await params;
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const response = await fetch(`${API_URL}/admin/organizations/${orgId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });

  if (response.status === 204) {
    return new NextResponse(null, { status: 204 });
  }
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
