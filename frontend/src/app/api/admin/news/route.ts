import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function authHeaders() {
  const token = (await cookies()).get("access_token")?.value;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function GET() {
  const headers = await authHeaders();
  if (!("Authorization" in headers)) {
    return NextResponse.json({ detail: "Non authentifié" }, { status: 401 });
  }
  const response = await fetch(`${API_URL}/admin/news`, { headers, cache: "no-store" });
  return NextResponse.json(await response.json(), { status: response.status });
}

export async function POST(request: NextRequest) {
  const headers = await authHeaders();
  if (!("Authorization" in headers)) {
    return NextResponse.json({ detail: "Non authentifié" }, { status: 401 });
  }
  const body = await request.json();
  const response = await fetch(`${API_URL}/admin/news`, {
    method: "POST",
    headers: { ...headers, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return NextResponse.json(await response.json(), { status: response.status });
}
