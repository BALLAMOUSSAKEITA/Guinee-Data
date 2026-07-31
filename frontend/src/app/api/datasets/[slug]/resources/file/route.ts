import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import { AUTH_COOKIES } from "@/lib/auth";
import { API_URL } from "@/lib/auth-route";

async function getToken() {
  const store = await cookies();
  return store.get(AUTH_COOKIES.access)?.value;
}

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ slug: string }> },
) {
  const { slug } = await params;
  const token = await getToken();
  if (!token) {
    return NextResponse.json({ detail: "Authentification requise" }, { status: 401 });
  }

  const formData = await request.formData();
  const uploadForm = new FormData();
  for (const [key, value] of formData.entries()) {
    uploadForm.append(key, value);
  }

  const response = await fetch(`${API_URL}/datasets/${slug}/resources/file`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: uploadForm,
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
