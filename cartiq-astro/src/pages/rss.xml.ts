import type { APIRoute } from 'astro';

const API_URL = import.meta.env.API_URL || 'http://localhost:8000';
const siteUrl = import.meta.env.SITE_URL || 'https://cartiq.ai';

function esc(s: string) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

export const GET: APIRoute = async () => {
  let products: any[] = [];
  let categories: any[] = [];
  let searches: any[] = [];

  try {
    const res = await fetch(`${API_URL}/v1/sitemap/dynamic-urls`);
    if (res.ok) {
      const data = await res.json();
      products = (data.products || []).slice(0, 50);
      categories = data.categories || [];
      searches = (data.searches || []).slice(0, 20);
    }
  } catch {}

  let xml = '<?xml version="1.0" encoding="UTF-8"?>\n';
  xml += '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n';
  xml += `<title>CartIQ - Smart Shopping Assistant</title>\n`;
  xml += `<link>${siteUrl}</link>\n`;
  xml += `<description>AI-powered product search, buying guides, and shopping recommendations.</description>\n`;
  xml += `<language>en</language>\n`;
  xml += `<atom:link href="${siteUrl}/rss.xml" rel="self" type="application/rss+xml"/>\n`;

  for (const p of products) {
    const title = `${esc(p.name)} \u2014 ${p.price ? (p.currency || '$') + p.price : 'N/A'}`;
    xml += `<item>\n<title>${title}</title>\n`;
    xml += `<link>${siteUrl}/products/${p.slug}</link>\n`;
    xml += `<description>${esc(p.description || '')} | Brand: ${esc(p.brand || '')} | Rating: ${p.rating || 'N/A'}/5</description>\n`;
    xml += `<guid isPermaLink="true">${siteUrl}/products/${p.slug}</guid>\n</item>\n`;
  }

  for (const c of categories) {
    xml += `<item>\n<title>${esc(c.name)} \u2014 Category</title>\n`;
    xml += `<link>${siteUrl}/categories/${c.slug}</link>\n`;
    xml += `<description>${esc(c.description || 'Browse ' + c.name + ' on CartIQ.')}</description>\n`;
    xml += `<guid isPermaLink="true">${siteUrl}/categories/${c.slug}</guid>\n</item>\n`;
  }

  for (const s of searches) {
    xml += `<item>\n<title>Search: ${esc(s.query)}</title>\n`;
    xml += `<link>${siteUrl}/s/${s.slug}</link>\n`;
    xml += `<description>AI-powered search results for "${esc(s.query)}" on CartIQ.</description>\n`;
    xml += `<guid isPermaLink="true">${siteUrl}/s/${s.slug}</guid>\n</item>\n`;
  }

  xml += '</channel>\n</rss>';

  return new Response(xml, {
    headers: { 'Content-Type': 'application/rss+xml' },
  });
};
