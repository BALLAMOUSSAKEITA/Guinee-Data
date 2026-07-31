import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function token() {
  return (await cookies()).get(AUTH_COOKIES.access)?.value;
}

export async function GET() {
  const t = await token();
  if (!t) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const response = await fetch(`${API_URL}/api/v1/webhooks`, {
    headers: { Authorization: `Bearer ${t}` },
    cache: "no-store",
  });
  return NextResponse.json(await response.json(), { status: response.status });
}

export async function POST(request: NextRequest) {
  const t = await token();
  if (!t) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });
  const body = await request.json();
  const response = await fetch(`${API_URL}/api/v1/webhooks`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${t}` },
    body: JSON.stringify(body),
  });
  return NextResponse.json(await response.json(), { status: response.status });
}
