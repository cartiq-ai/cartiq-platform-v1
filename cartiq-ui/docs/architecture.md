# CartIQ UI Architecture

## High-Level Data Flow

```
Browser ──► Vue Router ──► View Component
                │               │
                │               ├──► Pinia Store ◄──► Axios ──► cartiq-api REST
                │               │
                │               └──► EventSource (SSE) ──► cartiq-api NNG pub/sub
                │
                └──► Auth Guard (beforeEach)
```

## Component Tree

### Actual Implementation (21 source files)

```
App.vue
├── NavBar.vue (layout/)
│     └── auth state, responsive menu
├── Router View
│     ├── Home.vue — landing page with hero search
│     ├── Login.vue (auth/) — magic link email form
│     ├── VerifyMagicLink.vue (auth/) — token verification
│     ├── Dashboard.vue — stats, recent searches
│     ├── Search.vue — AI search interface
│     │     ├── MobileSearchSheet.vue — mobile search panel
│     │     └── RealtimeStatus.vue — SSE connection indicator
│     ├── Tasks.vue — task list with progress
│     │     ├── MobileTaskCard.vue — mobile task card
│     │     ├── TaskDetailsModal.vue — task details popup
│     │     └── RealtimeStatus.vue — SSE connection indicator
│     └── Profile.vue — user settings
└── Notifications (toast queue)
```

### Directory Map

| Directory | Status | Contents |
|-----------|--------|----------|
| `components/layout/` | Partial | NavBar.vue |
| `components/` | Partial | MobileSearchSheet, MobileTaskCard, RealtimeStatus, TaskDetailsModal |
| `components/common/` | **Empty** | Planned for shared UI components |
| `components/search/` | **Empty** | Planned for search-specific components |
| `components/ui/` | **Empty** | Planned for base UI primitives |
| `components/user/` | **Empty** | Planned for user-specific components |
| `views/` | Complete | Home, Search, Dashboard, Tasks, Profile |
| `views/auth/` | Complete | Login, VerifyMagicLink |
| `stores/` | Partial | auth.ts, realtime.ts, notifications.ts |
| `services/` | Partial | api.ts only |
| `composables/` | Partial | useResponsive.ts only |
| `router/` | Complete | index.ts (7 routes, lazy-loaded, auth guards) |
| `styles/` | Complete | main.css (TailwindCSS) |
| `types/` | **Empty** | Planned for shared TS types |
| `utils/` | **Empty** | Planned for utility functions |

## Routing

7 active routes + catch-all, all lazy-loaded via dynamic imports.

```
/           → Home.vue          (public)
/login      → auth/Login.vue    (guest only → redirects to /dashboard if auth'd)
/verify     → auth/VerifyMagicLink.vue (public)
/dashboard  → Dashboard.vue     (auth required → redirects to /login)
/search     → Search.vue        (auth required)
/tasks      → Tasks.vue         (auth required)
/profile    → Profile.vue       (auth required)
/*          → redirect to /
```

**Navigation Guards:**
1. `authStore.init()` — restore session from stored token if not yet loaded
2. `requiresAuth` check — redirect to `/login?redirect=<path>` if unauthenticated
3. `guestOnly` check — redirect to `/dashboard` if already authenticated

## State Management

### authStore (auth.ts)
```
State:    user, token, isAuthenticated
Actions:  login(email), verifyToken(token), logout(), init()
Storage:  token persisted to localStorage
```

### realtimeStore (realtime.ts)
```
State:    active connections, task progress map
Actions:  connect(taskId), disconnect(taskId)
Events:   search.started, search.progress, search.products_found, search.completed, search.error
```

### notificationsStore (notifications.ts)
```
State:    notification queue
Actions:  addNotification(type, message), removeNotification(id)
```

## API Integration

### REST (Axios)
- Base client: `services/api.ts`
- Interceptors handle auth token injection
- Dev proxy: `/v1` → `http://localhost:8000` (vite.config.ts)

### SSE (EventSource)
- Native `EventSource` API for real-time search progress
- Endpoint: `/v1/search/{search_id}/stream`
- Event types: `search.started`, `search.progress`, `search.products_found`, `search.analysis_ready`, `search.completed`, `search.error`

## Build Configuration

**Vite** (`vite.config.ts`):
- Port: 3000
- `/v1` proxy → `http://localhost:8000`
- `@/` alias → `./src/`
- Output: `dist/`
- Sourcemaps enabled

**TailwindCSS** (`tailwind.config.js`): Content paths scan `src/**/*.{vue,js,ts,jsx,tsx}`.

**TypeScript** (`tsconfig.json`): Vue 3 + Vite config with `@/` path alias.
