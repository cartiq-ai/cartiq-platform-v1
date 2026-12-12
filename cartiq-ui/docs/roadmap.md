# CartIQ UI Roadmap

Priorities within each tier are ordered.

## Near-Term (Next 1–2 Months)

- [ ] Create base UI component library: Button, Modal, Input, Card, Spinner, Toast
- [ ] Create shared TypeScript types in `src/types/`
- [ ] Add keyboard shortcut for search (`Ctrl+K` / `Cmd+K`)
- [ ] Add consistent loading, error, and empty states across all views
- [ ] Create SearchInput and ProductCard components (needed for search flow)
- [ ] Create UserMenu and UserAvatar components (needed for profile/nav)

## Medium-Term (3–6 Months)

- [ ] Dark mode support (TailwindCSS dark mode class strategy)
- [ ] Accessibility audit: ARIA labels, screen reader support, keyboard navigation
- [ ] PWA support: service worker, offline fallback page, push notifications
- [ ] End-to-end tests (Cypress or Playwright)
- [ ] Component storybook/documentation
- [ ] Performance: virtual scrolling for large lists, image lazy loading, code splitting beyond route level
- [ ] Fill remaining component directories: FilterSidebar, SearchSuggestions, ChatMessage, ProductModal, SaveItemButton, SearchHistoryItem

## Long-Term (6+ Months)

- [ ] Internationalization (i18n)
- [ ] Real-time notifications (push API)
- [ ] Advanced search filters UI
- [ ] Admin dashboard for system monitoring

## Completed

- [x] Vue 3 + TypeScript + Vite project setup
- [x] TailwindCSS + Headless UI integration
- [x] Pinia stores: auth, realtime, notifications
- [x] Vue Router with lazy loading and auth guards
- [x] Axios API client
- [x] Landing page (Home)
- [x] Magic link authentication flow (Login + Verify)
- [x] Dashboard view
- [x] Search view with SSE
- [x] Tasks view with progress tracking
- [x] Profile view
- [x] Mobile-responsive layout
- [x] Mobile-specific components (MobileSearchSheet, MobileTaskCard)
- [x] SSE connection status indicator (RealtimeStatus)
- [x] Task details modal (TaskDetailsModal)
- [x] Responsive composable (useResponsive)
- [x] Notification toast system
- [x] Production build with type checking
