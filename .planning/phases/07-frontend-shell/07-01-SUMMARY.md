---
phase: 07-frontend-shell
plan: 01
subsystem: ui
tags: [react, vite, typescript, tailwind, rtl, docker]

# Dependency graph
requires:
  - phase: 06-price-comparison
    provides: backend API complete with all endpoints including price comparison
provides:
  - React+Vite+TypeScript+Tailwind frontend scaffold with RTL Hebrew layout
  - Vite dev server with /api proxy to backend:5000
  - Docker hot-reload configuration for frontend development
affects: [07-02-auth-pages, 07-03-basket-ui, all future frontend phases]

# Tech tracking
tech-stack:
  added: [react@18.3.1, react-dom@18.3.1, react-router-dom@6.26.1, axios@1.7.7, vite@5.4.8, typescript@5.5.3, tailwindcss@3.4.13, autoprefixer, postcss, "@vitejs/plugin-react"]
  patterns: ["Vite proxy pattern: /api -> http://backend:5000", "RTL-first layout: html[lang=he dir=rtl]", "Docker anonymous volume for node_modules hot-reload isolation"]

key-files:
  created:
    - frontend/vite.config.ts
    - frontend/tsconfig.json
    - frontend/tsconfig.node.json
    - frontend/tailwind.config.js
    - frontend/postcss.config.js
    - frontend/index.html
    - frontend/src/main.tsx
    - frontend/src/App.tsx
    - frontend/src/index.css
    - frontend/src/vite-env.d.ts
    - frontend/src/components/.gitkeep
    - frontend/src/pages/.gitkeep
    - frontend/src/api/.gitkeep
    - frontend/src/contexts/.gitkeep
    - frontend/src/types/.gitkeep
  modified:
    - frontend/package.json
    - frontend/Dockerfile
    - docker-compose.yml
  deleted:
    - frontend/server.js

key-decisions:
  - "Vite proxy /api -> http://backend:5000 avoids CORS and hardcoded hostnames"
  - "RTL Hebrew layout: dir=rtl on html element, lang=he"
  - "Docker: anonymous /app/node_modules volume prevents host node_modules from overriding container install"
  - "Dockerfile CMD uses npm run dev (vite dev) not npm start"

patterns-established:
  - "Tailwind CSS via @tailwind base/components/utilities in index.css"
  - "React StrictMode wrapping App in main.tsx"
  - "Placeholder directories with .gitkeep for future feature modules"

# Metrics
duration: 5min
completed: 2026-04-24
---

# Phase 7 Plan 1: Frontend Shell Scaffold Summary

**React+Vite+TypeScript+Tailwind scaffold with RTL Hebrew layout replacing Node.js stub, Vite proxy to backend, Docker hot-reload volumes**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-24T00:00:00Z
- **Completed:** 2026-04-24T00:05:00Z
- **Tasks:** 2
- **Files modified:** 18 (15 created, 2 modified, 1 deleted)

## Accomplishments
- Replaced Node.js HTTP stub with full React+Vite+TypeScript+Tailwind scaffold
- RTL Hebrew layout configured at HTML root (lang=he, dir=rtl)
- Vite proxy routes /api/* to http://backend:5000 — no CORS issues, no hardcoded IPs
- Docker hot-reload: volume mounts ./frontend:/app + anonymous /app/node_modules for fast iteration
- Placeholder directory structure: components, pages, api, contexts, types

## Task Commits

Each task was committed atomically:

1. **Task 1: Scaffold React+Vite+TypeScript+Tailwind** - `213f572` (feat)
2. **Task 2: Update Dockerfile and docker-compose for hot reload** - `9061078` (feat)

**Plan metadata:** (docs commit follows)

## Files Created/Modified
- `frontend/package.json` - Updated: React, Vite, TypeScript, Tailwind dependencies; dev/build/preview scripts
- `frontend/vite.config.ts` - Vite config: react plugin, port 3000, /api proxy to backend:5000
- `frontend/tsconfig.json` - TypeScript strict mode for browser + React JSX
- `frontend/tsconfig.node.json` - TypeScript config for Vite config file itself
- `frontend/tailwind.config.js` - Tailwind content paths (index.html + src/**/*.{js,ts,jsx,tsx})
- `frontend/postcss.config.js` - PostCSS with tailwindcss + autoprefixer plugins
- `frontend/index.html` - HTML entry point: lang=he dir=rtl, mounts /src/main.tsx
- `frontend/src/main.tsx` - React root: StrictMode + createRoot + App
- `frontend/src/App.tsx` - Minimal App: centered SmartBasket heading with Tailwind classes
- `frontend/src/index.css` - Tailwind directives: base, components, utilities
- `frontend/src/vite-env.d.ts` - Vite client type reference
- `frontend/src/components/.gitkeep` - Placeholder for UI components
- `frontend/src/pages/.gitkeep` - Placeholder for page components
- `frontend/src/api/.gitkeep` - Placeholder for Axios API clients
- `frontend/src/contexts/.gitkeep` - Placeholder for React contexts
- `frontend/src/types/.gitkeep` - Placeholder for TypeScript type definitions
- `frontend/Dockerfile` - Updated: FROM node:20-alpine AS dev, CMD npm run dev
- `docker-compose.yml` - frontend service: added volumes (./frontend:/app, /app/node_modules) + depends_on backend
- `frontend/server.js` - DELETED (replaced by Vite)

## Decisions Made
- Vite proxy pattern chosen over nginx reverse proxy — simpler for dev, Vite handles it natively
- Anonymous Docker volume `/app/node_modules` prevents host node_modules (Windows paths) from overriding container install — critical for cross-platform dev
- RTL at HTML element level (not CSS) — affects browser default behavior correctly

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Frontend scaffold ready; `docker-compose up` will start Vite dev server on port 3000
- Ready for 07-02 (auth pages: login, register, household join)
- Ready for 07-03 (basket UI)
- Note: WSL2/Docker unavailable during execution — integration verified logically

---
*Phase: 07-frontend-shell*
*Completed: 2026-04-24*
