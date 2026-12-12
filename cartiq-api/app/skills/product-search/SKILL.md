# Product Search

Search for products matching a user's query. This skill handles the full product search pipeline: preference extraction, web search, page fetching, and product data extraction.

## Task

Given a user's product query, produce a ranked list of product recommendations.

## Steps

1. **Extract Preferences**: Parse the user's query to identify:
   - Product category (what are they looking for?)
   - Budget range (if specified)
   - Brand preference (if any)
   - Key features/requirements
   - Use case (what will they use it for?)

2. **Search**: Use `ollama_web_search` to find products matching the query. Try 2-3 different search formulations to get broad coverage.

3. **Fetch Details**: For the most promising results, use `ollama_web_fetch` to get detailed product information from individual pages.

4. **Extract Product Data**: For each product, extract:
   - Product name
   - Price (if available)
   - Key specifications/features
   - Availability
   - Source URL

5. **Rank and Present**: Synthesize findings into a ranked list ordered by how well each product matches the user's preferences. For each recommendation explain *why* it's a good match for this specific user.

## Output Format

Present results as a structured list:

**Top Recommendations for [query]**

1. **[Product Name]** — $price
   - Key features: ...
   - Why it fits: ...
   - [View product](url)

2. ...

## Notes

- If the user doesn't specify preferences, present a diverse range of options across price points
- Always include the source URL for every recommendation
- If ollama_web_search returns no results, try broader search terms
- Publish progress at each step so the UI can show real-time status
