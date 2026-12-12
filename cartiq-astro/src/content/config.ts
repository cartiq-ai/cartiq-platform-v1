import { defineCollection, z } from 'astro:content';

const landings = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    target_keywords: z.array(z.string()),
    products: z.array(z.string()).optional(),
    published_at: z.date(),
    updated_at: z.date().optional(),
  }),
});

export const collections = { landings };
