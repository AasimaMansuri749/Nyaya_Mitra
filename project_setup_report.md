# NyayaAI Frontend Project Setup Report

This report outlines the structural foundation, styling integration, and component relationships established for the **NyayaAI Legal Assistant Platform** frontend.

---

## 1. Project Scaffolding Overview

The project is scaffolded using **Vite + React (JavaScript)**. The root folder is split into logical blocks ready for future expansion:
* `frontend/`: The modular, feature-first React application.
* `backend/`: Placeholder directory for future API service implementation.
* `docs/`: Dedicated folder for architecture blueprints and documentation.

---

## 2. Directory Structure Blueprint

A feature-first architectural pattern has been established. Each product area (Auth, Chat, Documents, Profile, Settings) holds its own pages, UI components, custom hooks, API service layer, validations, and types.

Here is the exact folder layout created:

```text
NyayaAI/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   │   ├── images/
│   │   │   ├── icons/
│   │   │   └── logo/
│   │   │
│   │   ├── components/
│   │   │   ├── ui/          # Generic visual controls (buttons, inputs)
│   │   │   ├── common/      # Shared site components (loaders, errors)
│   │   │   └── layout/      # Shared layout sub-elements
│   │   │
│   │   ├── features/        # Modular, feature-contained layers
│   │   │   ├── landing/
│   │   │   │   └── pages/
│   │   │   │       └── LandingPage.jsx
│   │   │   │
│   │   │   ├── auth/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   │   ├── LoginPage.jsx
│   │   │   │   │   ├── SignupPage.jsx
│   │   │   │   │   └── ForgotPasswordPage.jsx
│   │   │   │   ├── api.js
│   │   │   │   ├── hooks.js
│   │   │   │   ├── validation.js
│   │   │   │   └── types.js
│   │   │   │
│   │   │   ├── chat/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   │   └── ChatPage.jsx
│   │   │   │   ├── api.js
│   │   │   │   ├── hooks.js
│   │   │   │   ├── utils.js
│   │   │   │   └── types.js
│   │   │   │
│   │   │   ├── documents/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   │   └── DocumentsPage.jsx
│   │   │   │   ├── api.js
│   │   │   │   ├── hooks.js
│   │   │   │   └── types.js
│   │   │   │
│   │   │   ├── profile/
│   │   │   │   ├── pages/
│   │   │   │   │   └── ProfilePage.jsx
│   │   │   │   └── components/
│   │   │   │
│   │   │   └── settings/
│   │   │       ├── pages/
│   │   │       │   └── SettingsPage.jsx
│   │   │       └── components/
│   │   │
│   │   ├── layouts/         # Overall page layout structures
│   │   │   ├── AuthLayout.jsx
│   │   │   └── MainLayout.jsx
│   │   │
│   │   ├── routes/          # Navigation and Guard Rails
│   │   │   ├── AppRouter.jsx
│   │   │   └── ProtectedRoute.jsx
│   │   │
│   │   ├── services/        # HTTP core settings
│   │   │   ├── axios.js
│   │   │   └── auth.js
│   │   │
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── utils/
│   │   ├── constants/
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   └── package.json
```

---

## 3. Technology Stack & Configuration

The application is configured with the following frameworks and utilities:

### 1. React & Vite
* **Vite** is set up for high-speed local development and module bundling.
* **React 19** is utilized as the application runtime.

### 2. Styling (Tailwind CSS v4)
We are using the newly released **Tailwind CSS v4** which features:
* Out-of-the-box integration using the native `@tailwindcss/vite` compiler plugin, removing the need for a legacy `tailwind.config.js` or `postcss.config.js`.
* Compilation of styles directly inside [index.css](file:///d:/project_sem_9/NyayaAI/frontend/src/index.css) via `@import "tailwindcss";`.

### 3. Server State & Queries (TanStack Query)
* A central `QueryClient` is instantiated in [App.jsx](file:///d:/project_sem_9/NyayaAI/frontend/src/App.jsx).
* Custom hooks inside features use TanStack Query (`useQuery` and `useMutation`) for data fetching, caching, and cache invalidation.

### 4. Router (React Router DOM v7)
* Integrated nested routing with layout containers.
* **ProtectedRoute** guard restricts access to authenticated pages.

---

## 4. Logical Walkthrough of App Components

### Layouts
* **[AuthLayout](file:///d:/project_sem_9/NyayaAI/frontend/src/layouts/AuthLayout.jsx)**: A centered, clean view shell designed for authentication flows (Login, Signup, Forgot Password).
* **[MainLayout](file:///d:/project_sem_9/NyayaAI/frontend/src/layouts/MainLayout.jsx)**: A dashboard shell featuring a dark left sidebar navigation menu, a dynamic header, and a scrollable content area.

### Routing Table
* `/` → Landing Page (public)
* `/login` → Login Page (public/auth shell)
* `/signup` → Signup Page (public/auth shell)
* `/forgot-password` → Forgot Password Page (public/auth shell)
* `/chat` → Main Legal Assistant Chat Page (auth protected)
* `/documents` → Document Management & Upload Page (auth protected)
* `/profile` → Profile Details & Update Page (auth protected)
* `/settings` → Application Preference Page (auth protected)

### Services & API Integration
* **[axios.js](file:///d:/project_sem_9/NyayaAI/frontend/src/services/axios.js)**: Configures default URL matching `import.meta.env.VITE_API_URL || 'http://localhost:8000/api'`. It dynamically appends the bearer token to all request headers and handles global response exceptions (like `401 Unauthorized`).
* **[auth.js](file:///d:/project_sem_9/NyayaAI/frontend/src/services/auth.js)**: Manages local storage session keys and token parsing helper functions.

---

## 5. Verification status

A full production compilation was executed inside the frontend workspace:
```bash
npm run build
```
The project built successfully:
* Core JS chunks: `dist/assets/index-B6DspWYz.js` (~261.14 kB)
* Compiled CSS layout: `dist/assets/index-D0VbGjs9.css` (~11.22 kB)
* No syntax errors, invalid imports, or compiler blockages were found.
