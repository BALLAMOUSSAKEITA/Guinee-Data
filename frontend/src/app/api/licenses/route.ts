import { NextResponse } from "next/server";
import { API_URL } from "@/lib/auth-route";

export async function GET() {
  const response = await fetch(`${API_URL}/licenses`, { cache: "no-store" });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
