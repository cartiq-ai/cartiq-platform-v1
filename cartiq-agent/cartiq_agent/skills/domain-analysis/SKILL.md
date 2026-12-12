# Domain Analysis

Analyze an e-commerce website to generate a crawler configuration. This skill handles the full analysis pipeline for a single domain: page structure analysis, selector identification, sitemap discovery, and config generation.

## Task

Given an e-commerce domain, produce a complete `fixtures/domains/{domain}.json` configuration file.

## Steps

1. **Fetch Core Pages**: Use `WebFetch` to fetch:
   - The homepage
   - A product page (find one from homepage links or search)
   - A category/listing page
   - `/robots.txt` and `/sitemap.xml`

2. **Identify URL Patterns**: From the fetched pages, identify:
   - Product page URL patterns (e.g., `/products/*`, `/p/*`, `/item/*`)
   - Category/collection page URL patterns
   - Pagination pattern (query param like `?page=N` or path-based)

3. **Find Sitemaps**: Check:
   - `/sitemap.xml`
   - `/robots.txt` for Sitemap directives
   - Common alternative paths: `/sitemap_index.xml`, `/sitemap-index.xml`

4. **Detect JS Rendering Needs**: Check if the site:
   - Is a Single Page Application (SPA)
   - Loads product data via API calls
   - Has minimal static HTML content
   - Set `requires_javascript: true` if any of these apply

5. **Identify CSS Selectors**: For a product page, find selectors for:
   - Product name (typically `h1` or `.product-title`)
   - Price (look for currency symbols, `.price`, `[itemprop="price"]`)
   - Product description (main content area)
   - Product images (img tags in gallery/hero area)
   - SKU/Product ID (often in a `.sku` or `[data-sku]` element)
   - Availability/stock status

6. **Write Config**: Use `Write` to create the file at the path specified by the agent. Follow the schema exactly:
```json
{
  "domain": "example.com",
  "product_url_patterns": ["/product/*"],
  "category_url_patterns": ["/category/*"],
  "pagination_pattern": "?page={page}",
  "requires_javascript": false,
  "selectors": {
    "product_name": "h1.product-title",
    "price": ".price-current",
    "description": ".product-description",
    "images": ".product-image img",
    "sku": ".product-sku",
    "availability": ".stock-status"
  },
  "sitemap_urls": ["https://example.com/sitemap.xml"]
}
```

## Notes

- Test selectors against multiple product pages to ensure they're not page-specific
- If the site uses a common e-commerce platform (Shopify, WooCommerce, Magento), note it — standard selectors often work
- Prefer data attributes (`[data-sku]`, `[itemprop="price"]`) over CSS classes when available — they're more stable
- The output file goes in the cartiq-crawler package's fixtures directory
