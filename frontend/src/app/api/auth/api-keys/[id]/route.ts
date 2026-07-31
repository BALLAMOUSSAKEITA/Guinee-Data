import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

export async function DELETE(
  _request: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });

  const response = await fetch(`${API_URL}/users/me/api-keys/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  if (response.status === 204) return new NextResponse(null, { status: 204 });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
