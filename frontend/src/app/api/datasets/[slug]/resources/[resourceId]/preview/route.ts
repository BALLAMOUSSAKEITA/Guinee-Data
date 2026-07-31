import { NextRequest, NextResponse } from "next/server";
import { API_URL } from "@/lib/auth-route";

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ slug: string; resourceId: string }> },
) {
  const { slug, resourceId } = await params;
  const response = await fetch(
    `${API_URL}/datasets/${slug}/resources/${resourceId}/preview`,
    { cache: "no-store" },
  );
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
