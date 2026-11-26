import { NextResponse, type NextRequest } from "next/server";

// Cheap presence check only. Real authorization is enforced by the API on every request.
const SESSION_COOKIES = ["orbita_access", "orbita_refresh"];

export function middleware(request: NextRequest) {
  const hasSession = SESSION_COOKIES.some((name) => request.cookies.get(name));
  if (hasSession) return NextResponse.next();

  const url = request.nextUrl.clone();
  url.pathname = "/login";
  url.search = `?next=${encodeURIComponent(request.nextUrl.pathname)}`;
  return NextResponse.redirect(url);
}

export const config = {
  matcher: ["/app/:path*", "/admin/:path*"],
};
