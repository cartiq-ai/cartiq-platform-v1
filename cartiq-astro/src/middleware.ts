import { defineMiddleware } from 'astro:middleware';

const PROTECTED_ROUTES = ['/dashboard', '/search', '/tasks', '/profile'];
const API_URL = import.meta.env.API_URL || 'http://localhost:8000';

export const onRequest = defineMiddleware(async (context, next) => {
  const token = context.cookies.get('auth_token')?.value;

  if (token) {
    try {
      const response = await fetch(`${API_URL}/v1/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (response.ok) {
        const data = await response.json();
        context.locals.user = data.data || data;
        context.locals.token = token;
      }
    } catch {
      // Token invalid, proceed as guest
    }
  }

  const path = context.url.pathname;
  const isProtected = PROTECTED_ROUTES.some((r) => path.startsWith(r));

  if (isProtected && !context.locals.user) {
    return context.redirect(`/login?redirect=${encodeURIComponent(path)}`);
  }

  // Redirect authenticated users away from guest-only pages
  if (path === '/login' && context.locals.user) {
    return context.redirect('/dashboard');
  }

  return next();
});
