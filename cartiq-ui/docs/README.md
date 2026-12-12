# CartIQ UI Documentation

## Index

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | Component tree, routing, stores, SSE integration |
| [status.md](status.md) | Current implementation status — what exists vs planned |
| [roadmap.md](roadmap.md) | Planned work and priorities |
| [archive/](archive/) | Historical design docs (original aspirational architecture) |

## Package Overview

CartIQ UI is the Vue.js 3 SPA frontend. It provides the search interface, user dashboard, and real-time task tracking. Communicates with cartiq-api via REST (Axios) and SSE (EventSource).

**Tech**: Vue 3, TypeScript, Vite, Pinia, Vue Router, TailwindCSS, Headless UI.

See [../README.md](../README.md) for quick start and route listing.
