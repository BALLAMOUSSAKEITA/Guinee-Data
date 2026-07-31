import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

export async function DELETE(
  _req: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const t = (await cookies()).get(AUTH_COOKIES.access)?.value;
  if (!t) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const response = await fetch(`${API_URL}/api/v1/webhooks/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${t}` },
  });
  if (response.status === 204) return new NextResponse(null, { status: 204 });
  return NextResponse.json(await response.json(), { status: response.status });
}
