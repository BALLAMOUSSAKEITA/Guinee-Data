import { NextRequest, NextResponse } from "next/server";
import { API_URL } from "@/lib/auth-route";

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ slug: string }> },
) {
  const { slug } = await params;
  const forwarded = request.headers.get("x-forwarded-for");
  const ip = forwarded?.split(",")[0]?.trim() ?? "unknown";

  const response = await fetch(`${API_URL}/datasets/${slug}/view`, {
    method: "POST",
    headers: { "X-Forwarded-For": ip },
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
