import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

export async function GET(request: NextRequest) {
  const store = await cookies();
  const token = store.get(AUTH_COOKIES.access)?.value;
  if (!token) return NextResponse.json({ detail: "Auth requise" }, { status: 401 });

  const period = request.nextUrl.searchParams.get("period") ?? "month";
  const response = await fetch(`${API_URL}/admin/stats/export?format=csv&period=${period}`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    return NextResponse.json({ detail: "Export impossible" }, { status: response.status });
  }

  const csv = await response.text();
  return new NextResponse(csv, {
    status: 200,
    headers: {
      "Content-Type": "text/csv; charset=utf-8",
      "Content-Disposition": `attachment; filename="stats-data-guinee-${period}.csv"`,
    },
  });
}
