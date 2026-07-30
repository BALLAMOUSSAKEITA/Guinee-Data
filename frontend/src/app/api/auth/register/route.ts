import { NextRequest, NextResponse } from "next/server";
import { TokenPair } from "@/lib/auth";
import { API_URL, setAuthCookies } from "@/lib/auth-route";

export async function POST(request: NextRequest) {
  const body = await request.json();

  const backendResponse = await fetch(`${API_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await backendResponse.json();

  if (!backendResponse.ok) {
    return NextResponse.json(data, { status: backendResponse.status });
  }

  const response = NextResponse.json({ message: "Inscription réussie" }, { status: 201 });
  setAuthCookies(response, data as TokenPair);
  return response;
}
