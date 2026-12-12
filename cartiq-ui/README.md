# CartIQ UI

Vue.js 3 Single-Page Application for the CartIQ platform.

## Features

- **AI Search Interface**: Conversational product search with real-time SSE updates
- **User Dashboard**: Stats, recent searches, task tracking
- **Magic Link Authentication**: Passwordless login flow
- **Mobile-First Design**: Responsive layout with mobile-specific components
- **Real-Time Task Tracking**: SSE-based progress indicators for long-running searches

## Tech Stack

Vue 3, TypeScript, Vite, Pinia, Vue Router, TailwindCSS, Headless UI, Heroicons, Axios.

## Quick Start

```bash
cd cartiq-ui
npm install
npm run dev        # Starts on port 3000, proxies /v1 → localhost:8000
npm run build      # Production build
npm run type-check # TypeScript validation
```

## Routes

| Route | Auth | Purpose |
|-------|------|---------|
| `/` | Public | Landing page with hero search |
| `/login` | Guest only | Magic link login form |
| `/verify` | Public | Magic link verification |
| `/dashboard` | Required | User stats and recent activity |
| `/search` | Required | AI search interface with SSE |
| `/tasks` | Required | Real-time task progress tracking |
| `/profile` | Required | User profile and settings |

## Documentation

- [Architecture](docs/architecture.md) — component tree, stores, routing, SSE integration
- [Status](docs/status.md) — what's implemented vs planned
- [Roadmap](docs/roadmap.md) — planned work and priorities
