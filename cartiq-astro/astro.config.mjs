import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import vue from '@astrojs/vue';
import tailwind from '@astrojs/tailwind';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: process.env.SITE_URL || 'https://cartiq.ai',
  output: 'server',
  adapter: node({
    mode: 'standalone',
  }),
  integrations: [
    tailwind({
      config: { applyBaseStyles: false },
    }),
    vue({
      appEntrypoint: '/src/pages/_app',
    }),
    sitemap({
      filter: (page) => !page.includes('/verify'),
    }),
  ],
  vite: {
    ssr: {
      noExternal: ['@headlessui/vue', '@heroicons/vue'],
    },
  },
});
