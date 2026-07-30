import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { AUTH_COOKIES } from "@/lib/auth";

const protectedPaths = ["/mon-compte", "/admin"];
const authPaths = ["/connexion", "/inscription"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const accessToken = request.cookies.get(AUTH_COOKIES.access)?.value;

  const isProtected = protectedPaths.some(
    (p) => pathname === p || pathname.startsWith(`${p}/`),
  );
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
  matcher: ["/mon-compte/:path*", "/admin/:path*", "/connexion", "/inscription"],
};
