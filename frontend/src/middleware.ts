import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { AUTH_COOKIES } from "@/lib/auth";

const protectedPaths = ["/mon-compte", "/admin", "/organisations/nouvelle", "/producteur"];
const authPaths = ["/connexion", "/inscription"];

function isOrgProtectedPath(pathname: string): boolean {
  return (
    pathname.endsWith("/membres") ||
    pathname.endsWith("/modifier") ||
    pathname === "/organisations/nouvelle"
  );
}

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const accessToken = request.cookies.get(AUTH_COOKIES.access)?.value;

  const isProtected =
    protectedPaths.some((p) => pathname === p || pathname.startsWith(`${p}/`)) ||
    isOrgProtectedPath(pathname);
  const isAuthPage = authPaths.some((p) => pathname === p);

  if (isProtected && !accessToken) {
    const loginUrl = new URL("/connexion", request.url);
    loginUrl.searchParams.set("redirect", pathname);
    return NextResponse.redirect(loginUrl);
  }

  if (isAuthPage && accessToken) {
    return NextResponse.redirect(new URL("/mon-compte", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    "/mon-compte/:path*",
    "/admin/:path*",
    "/producteur/:path*",
    "/connexion",
    "/inscription",
    "/organisations/nouvelle",
    "/organisations/:slug/membres",
    "/organisations/:slug/modifier",
  ],
};
