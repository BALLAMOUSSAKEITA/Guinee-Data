import { NextRequest, NextResponse } from "next/server";
import { TokenPair } from "@/lib/auth";
import { API_URL, setAuthCookies } from "@/lib/auth-route";

export async function POST(request: NextRequest) {
  const body = await request.json();
  const forwarded = request.headers.get("x-forwarded-for");
  const ip = forwarded?.split(",")[0] ?? "unknown";

  const backendResponse = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Forwarded-For": ip,
    },
    body: JSON.stringify(body),
  });

  const data = await backendResponse.json();

  if (!backendResponse.ok) {
    return NextResponse.json(data, { status: backendResponse.status });
  }

  const response = NextResponse.json({ message: "Connexion réussie" });
  setAuthCookies(response, data as TokenPair);
  return response;
}
