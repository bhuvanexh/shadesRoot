# Shades — Frontend Architecture & Best Practices

**Framework:** React 19 (Vite)
**Language:** JavaScript / JSX only — no TypeScript
**Styling:** Tailwind CSS + custom CSS for pastel-soft tokens
**Client state:** Redux Toolkit + Redux Persist (auth + UI only)
**Server state:** TanStack Query (everything fetched from the API)
**Forms:** React Hook Form + Yup
**Routing:** React Router DOM v6
**3D Globe:** Three.js via `react-globe.gl`
**2D Map:** D3 + GeoJSON (custom SVG/canvas)
**Animations:** Framer Motion

> Every contributor and AI agent working on this codebase must follow these conventions.
> Also read: `PRODUCT.md` (product spec) and `BACKEND_ARCHITECTURE.md` (API contracts).

---

## 1. Stack Justification

This is not an admin dashboard. Stack choices reflect that:

| Concern | Choice | Why |
|---|---|---|
| Framework | React 19 + Vite | Familiar, fast HMR, mature ecosystem |
| Language | JavaScript | Matches team preference; no TS overhead |
| Client state | Redux Toolkit (auth, UI prefs, onboarding) | Persisted, globally accessible, sync access |
| Server state | TanStack Query | Cluster fetches, conversations, matching results — all need caching, refetching, polling, optimistic updates. Doing this in Redux thunks would balloon the code |
| 3D Globe | `react-globe.gl` (Three.js wrapper) | Purpose-built for our exact use case — points, labels, country polygons, atmosphere — saves weeks |
| 2D Map | D3 + custom SVG | Stylised atlas look needs full styling control; map libraries fight us on aesthetic |
| Animation | Framer Motion | Spring physics, gesture support, declarative |
| Forms | React Hook Form + Yup | Matches reference; performant; clean validation |
| Styling | Tailwind | Fast, consistent, easy to theme |
| Icons | `lucide-react` | One library, tree-shakeable |
| HTTP | axios | Familiar; great for interceptors |

---

## 2. Folder Structure

```
frontend/
├── public/
│   └── assets/
│       ├── globe-textures/
│       └── shade-icons/
├── src/
│   ├── assets/                       # Static images, fonts, geoJSON
│   │   ├── images/
│   │   ├── geo/
│   │   │   ├── countries-110m.json
│   │   │   └── countries-50m.json
│   │   └── fonts/
│   │
│   ├── components/                   # Shared, feature-agnostic UI
│   │   ├── buttons/
│   │   │   ├── PrimaryButton.jsx
│   │   │   ├── SecondaryButton.jsx
│   │   │   ├── CoralButton.jsx
│   │   │   └── IconButton.jsx
│   │   ├── inputs/
│   │   │   ├── TextInput.jsx
│   │   │   ├── SearchInput.jsx
│   │   │   ├── TagInput.jsx          # Multi-tag entry (used for hobbies, places)
│   │   │   ├── AutocompleteInput.jsx # Spotify artist search, etc.
│   │   │   ├── LocationPicker.jsx    # MapLibre + MapTiler interactive map picker (replaces granularity-pill input)
│   │   │   └── FileInput.jsx
│   │   ├── feedback/
│   │   │   ├── Loader.jsx            # Paper plane loader (signature)
│   │   │   ├── EmptyState.jsx
│   │   │   ├── ErrorState.jsx
│   │   │   └── ConfirmDialog.jsx
│   │   ├── layout/
│   │   │   ├── TopBar.jsx            # Avatar, notifications, view-mode toggle
│   │   │   ├── ShadeSwitcher.jsx     # Floating shade selector
│   │   │   ├── BottomDrawer.jsx      # Mobile profile drawer
│   │   │   ├── SideDrawer.jsx        # Desktop profile drawer
│   │   │   └── MainLayout.jsx
│   │   ├── data-display/
│   │   │   ├── ShadeBadge.jsx        # Pill showing shade name + icon
│   │   │   ├── Avatar.jsx
│   │   │   ├── LocationLabel.jsx     # Renders user.locationPlaceName + pin icon
│   │   │   ├── SocialHandlesList.jsx # Read-only icon row for connection-only handles
│   │   │   └── UserCard.jsx          # List view entry
│   │   ├── modal/
│   │   │   └── Modal.jsx
│   │   └── form/
│   │       ├── FormWrapper.jsx
│   │       ├── FormField.jsx
│   │       └── FormSection.jsx
│   │
│   ├── pages/                        # Route-level feature modules
│   │   ├── auth/
│   │   │   ├── Login.jsx
│   │   │   └── Register.jsx
│   │   ├── onboarding/
│   │   │   ├── index.jsx             # Coordinator — reads onboardingSlice step
│   │   │   └── steps/
│   │   │       ├── IdentityStep.jsx
│   │   │       ├── PickShadeStep.jsx
│   │   │       ├── FillShadeStep.jsx
│   │   │       ├── AnalyzingStep.jsx
│   │   │       ├── ReviewStep.jsx
│   │   │       └── CompleteStep.jsx
│   │   ├── world/                    # Main app
│   │   │   ├── index.jsx             # Renders TopBar + ShadeSwitcher + active view
│   │   │   └── components/
│   │   │       ├── ProfileDrawer.jsx
│   │   │       ├── ViewModeToggle.jsx
│   │   │       └── ClusterTooltip.jsx
│   │   ├── me/
│   │   │   ├── index.jsx             # Own profile + settings entry
│   │   │   ├── Settings.jsx
│   │   │   └── components/
│   │   │       └── SocialLinksEditor.jsx
│   │   ├── shades/
│   │   │   ├── UnlockShade.jsx       # Unlock a locked shade
│   │   │   ├── EditShade.jsx         # Edit unlocked shade
│   │   │   └── components/
│   │   │       └── ShadeMethodToggle.jsx  # Manual vs link
│   │   ├── connections/
│   │   │   ├── index.jsx             # Tabs: Incoming / Outgoing
│   │   │   └── components/
│   │   │       └── ConnectionRequestCard.jsx
│   │   ├── conversations/
│   │   │   ├── index.jsx             # Inbox list
│   │   │   ├── Conversation.jsx      # Single conversation
│   │   │   └── components/
│   │   │       ├── MessageBubble.jsx
│   │   │       └── MessageComposer.jsx
│   │   ├── matching/
│   │   │   ├── index.jsx             # AI Match results for a shade
│   │   │   └── components/
│   │   │       └── MatchResultCard.jsx
│   │   └── profile/
│   │       └── PublicProfile.jsx     # /u/:username
│   │
│   ├── globe/                        # 3D globe — separate from React tree concerns
│   │   ├── GlobeScene.jsx            # The react-globe.gl wrapper component
│   │   ├── layers/
│   │   │   ├── countriesLayer.js     # Country polygon config
│   │   │   ├── pointsLayer.js        # Cluster + user dot config
│   │   │   ├── labelsLayer.js        # Cluster + country labels
│   │   │   └── atmosphereLayer.js    # Background gradient + glow
│   │   ├── hooks/
│   │   │   ├── useGlobeViewport.js   # Tracks zoom + bbox, debounced
│   │   │   ├── useClusterShuffle.js  # Per-cluster label rotation timer
│   │   │   ├── useGlobeControls.js   # Auto-rotate, pause on interaction
│   │   │   └── useFitToUser.js       # Zoom-to on first load
│   │   └── theme/
│   │       └── globeTokens.js        # Pastel palette for 3D scene
│   │
│   ├── map2d/                        # 2D alternative
│   │   ├── Map2DScene.jsx
│   │   ├── projection.js             # D3 projection setup
│   │   └── hooks/
│   │       └── useMap2DViewport.js
│   │
│   ├── shades/                       # Shade UI registry — mirrors backend §8
│   │   ├── registry.js               # shadeId → { FillForm, Card, LinkInput, ... }
│   │   ├── music/
│   │   │   ├── MusicFillForm.jsx     # Uses AutocompleteInput w/ source="spotify-artists"
│   │   │   ├── MusicCard.jsx         # Profile drawer rendering
│   │   │   └── MusicIcon.jsx
│   │   ├── cinema/
│   │   │   ├── CinemaFillForm.jsx
│   │   │   ├── CinemaLinkInput.jsx   # Letterboxd username
│   │   │   ├── CinemaCard.jsx
│   │   │   └── CinemaIcon.jsx
│   │   ├── books/
│   │   ├── hobbies/
│   │   └── mood/
│   │
│   ├── redux/
│   │   ├── store.js                  # configureStore + persistConfig
│   │   ├── axiosClient.js            # Shared Axios instance + interceptors
│   │   └── slices/
│   │       ├── authSlice.js
│   │       ├── uiSlice.js            # active shade, view mode, drawer state
│   │       └── onboardingSlice.js
│   │
│   ├── api/                          # TanStack Query + raw API fns
│   │   ├── queryClient.js
│   │   ├── auth.js
│   │   ├── users.js
│   │   ├── shades.js
│   │   ├── globe.js                  # Cluster fetches
│   │   ├── geo.js                    # /geo/search + /geo/reverse hooks (powers LocationPicker)
│   │   ├── feed.js
│   │   ├── matching.js
│   │   ├── connections.js
│   │   ├── messaging.js
│   │   └── moderation.js
│   │
│   ├── router/
│   │   ├── index.jsx                 # All route definitions
│   │   ├── ProtectedRoute.jsx        # Auth guard
│   │   └── OnboardingGate.jsx        # Redirects to /onboarding if no shade unlocked
│   │
│   ├── validation/                   # Yup schemas
│   │   ├── authSchema.js
│   │   ├── userSchema.js
│   │   ├── shadeSchemas/
│   │   │   ├── musicSchema.js
│   │   │   ├── cinemaSchema.js
│   │   │   ├── booksSchema.js
│   │   │   ├── hobbiesSchema.js
│   │   │   └── moodSchema.js
│   │   ├── connectionSchema.js
│   │   ├── messageSchema.js
│   │   └── commonRules.js
│   │
│   ├── hooks/
│   │   ├── useAuth.js
│   │   ├── useDebounce.js
│   │   ├── useGeolocation.js         # Browser navigator.geolocation wrapper used by Register + Settings
│   │   ├── useViewMode.js            # 3D / 2D / List
│   │   ├── useActiveShade.js
│   │   └── useWindowSize.js
│   │
│   ├── utils/
│   │   ├── constants.js              # Shade IDs, view modes
│   │   ├── formatters.js
│   │   ├── socialUrls.js             # Per-platform URL builder + SOCIAL_PLATFORMS list
│   │   ├── shadeHelpers.js
│   │   └── animationVariants.js      # Framer Motion presets
│   │
│   ├── css/
│   │   └── global.css                # Tailwind directives + soft tokens + globe canvas styling
│   │
│   ├── App.jsx
│   └── main.jsx
│
├── index.html
├── vite.config.js
├── tailwind.config.js
├── postcss.config.js
├── .env
├── .env.example
└── package.json
```

**Why `globe/` and `map2d/` are top-level alongside `pages/` and `components/`:** the 3D and 2D views are not regular React components. They mix imperative Three.js / D3 code with React lifecycles. Keeping them isolated prevents their complexity from leaking into the rest of the codebase and lets us reason about them separately.

---

## 3. Design System

The aesthetic is **soft pastel paper-plane** — calm, light, slightly cartoonish but not childish. Not glassmorphism (that's a dashboard look). Not flat material design (too utilitarian). Think: a quiet morning, watercolour atlas, gentle motion.

### 3.1 Color Palette

```js
// tailwind.config.js — colors block
colors: {
  // Primary — periwinkle (anchor from paperplanes.world #959cd5)
  periwinkle: {
    50:  '#F4F5FF',
    100: '#E8EAFF',
    200: '#CFD3FE',
    300: '#B0B6F9',
    400: '#959CD5',   // base
    500: '#7B83C5',
    600: '#6169AE',
    700: '#4A5290',
  },

  // Secondary — sage (continents, success states)
  sage: {
    100: '#E7F0EA',
    200: '#C9DDD0',
    300: '#A8D5BA',
    400: '#88BC9C',   // base
    500: '#6BA381',
  },

  // Accent — coral (user dots, key CTAs)
  coral: {
    100: '#FEEDE8',
    200: '#FCD3C6',
    300: '#FAB4A1',
    400: '#FF8B73',   // base
    500: '#E66E55',
  },

  // Surface — cream (backgrounds, cards)
  cream: {
    50:  '#FAF8F3',
    100: '#F4EFE6',
    200: '#EAE1CF',
  },

  // Text — slate
  slate: {
    400: '#8F96A8',   // placeholders, captions
    600: '#515A75',   // secondary text
    800: '#2C3344',   // body text
  },

  error:   '#E5524A',
  warning: '#E8A857',
  success: '#7BA88A',
},
```

### 3.2 Typography

- **Font:** Manrope (200–800 weights via Google Fonts)
- **Fallback:** Inter, system-ui, sans-serif
- **Display sizes:** use Tailwind's `text-*` scale; no custom font sizes unless absolutely needed
- **Body color:** `text-slate-800`
- **Secondary text:** `text-slate-600`
- **Captions / metadata:** `text-slate-400 text-xs uppercase tracking-wider`

### 3.3 Tailwind Config

```js
// tailwind.config.js
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Manrope', 'Inter', 'sans-serif'],
      },
      colors: { /* see §3.1 */ },
      borderRadius: {
        soft: '20px',
        'soft-sm': '14px',
        'soft-xs': '10px',
        pill: '9999px',
      },
      boxShadow: {
        soft:      '0 4px 20px rgba(149, 156, 213, 0.08)',
        'soft-md': '0 8px 32px rgba(149, 156, 213, 0.12)',
        'soft-lg': '0 16px 48px rgba(149, 156, 213, 0.16)',
        coral:     '0 4px 16px rgba(255, 139, 115, 0.25)',
      },
      backdropBlur: {
        soft: '12px',
      },
      animation: {
        'paper-drift': 'paperDrift 6s ease-in-out infinite',
        'soft-pulse':  'softPulse 2s ease-in-out infinite',
        'label-fade':  'labelFade 0.4s ease-out',
      },
      keyframes: {
        paperDrift: {
          '0%, 100%': { transform: 'translateY(0) rotate(-2deg)' },
          '50%':      { transform: 'translateY(-8px) rotate(2deg)' },
        },
        softPulse: {
          '0%, 100%': { opacity: 0.6, transform: 'scale(1)' },
          '50%':      { opacity: 1,   transform: 'scale(1.05)' },
        },
        labelFade: {
          '0%':   { opacity: 0, transform: 'translateY(4px)' },
          '100%': { opacity: 1, transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
};
```

### 3.4 Global CSS Components

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@200;300;400;500;600;700;800&display=swap');

@layer base {
  body {
    @apply bg-cream-50 text-slate-800 font-sans antialiased;
  }
}

@layer components {
  /* Buttons */
  .btn-primary {
    @apply bg-periwinkle-400 text-white font-semibold px-6 py-3 rounded-pill
           shadow-soft hover:bg-periwinkle-500 active:scale-95
           transition-all duration-200
           disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-periwinkle-400;
  }

  .btn-secondary {
    @apply bg-cream-100 text-slate-800 font-medium px-6 py-3 rounded-pill
           hover:bg-cream-200 active:scale-95 transition-all duration-200
           disabled:opacity-50 disabled:cursor-not-allowed;
  }

  .btn-coral {
    @apply bg-coral-400 text-white font-semibold px-6 py-3 rounded-pill
           shadow-coral hover:bg-coral-500 active:scale-95 transition-all duration-200;
  }

  .btn-ghost {
    @apply text-slate-600 font-medium px-4 py-2 rounded-soft-sm
           hover:bg-cream-100 transition-colors duration-200;
  }

  /* Cards */
  .card-soft {
    @apply bg-white rounded-soft shadow-soft p-6;
  }

  .card-soft-sm {
    @apply bg-white rounded-soft-sm shadow-soft p-4;
  }

  /* Inputs */
  .input-soft {
    @apply bg-cream-50 border border-cream-200 rounded-soft-sm px-4 py-3
           text-slate-800 placeholder-slate-400
           focus:outline-none focus:ring-2 focus:ring-periwinkle-300
           focus:bg-white focus:border-transparent
           transition-all duration-200 w-full;
  }

  /* Pills (shade badges, location labels) */
  .pill {
    @apply inline-flex items-center gap-1.5 px-3 py-1 rounded-pill
           text-xs font-medium bg-cream-100 text-slate-600;
  }

  /* Scrollbar */
  .scrollbar-soft::-webkit-scrollbar { width: 6px; height: 6px; }
  .scrollbar-soft::-webkit-scrollbar-track { background: transparent; }
  .scrollbar-soft::-webkit-scrollbar-thumb {
    background: rgba(149, 156, 213, 0.2);
    border-radius: 9999px;
  }
  .scrollbar-soft::-webkit-scrollbar-thumb:hover {
    background: rgba(149, 156, 213, 0.4);
  }
}
```

### 3.5 MapTiler Maps

The LocationPicker uses **MapLibre GL** (the open-source Mapbox GL fork) as the renderer, with **MapTiler** vector tile styles as the basemap. Two things to keep consistent with the rest of the design system:

1. **CSS import.** MapLibre's stylesheet is imported once in `css/global.css` via `@import 'maplibre-gl/dist/maplibre-gl.css'` — without it, the map renders broken (missing tile UI chrome).
2. **Control overrides.** Out of the box MapLibre's zoom and attribution controls look like Mapbox/Google chrome — sharp corners, hard shadows. We override them inside `@layer components` in `global.css` to use `border-radius: 14px`, soft periwinkle-tinted shadows, and a periwinkle focus ring so they blend with the rest of the UI. Style pick: `basic-v2` (softer colors than the default `streets-v2`). Do NOT build a custom style from scratch — use the off-the-shelf MapTiler style that's closest to the pastel aesthetic.

### 3.6 Tone Rules

These are the design principles from `PRODUCT.md` §10 expressed visually:

- **No hard shadows.** Use soft, diffuse shadows that imply depth without weight.
- **No bright reds.** Errors are `#E5524A`, not pure red. Don't use red for non-error states (no "urgent" CTAs in red).
- **No emojis as load-bearing UI.** Icons via `lucide-react` only.
- **No exclamation marks** in any string. Period or nothing.
- **Animation duration target: 200–400ms.** Anything faster feels jumpy, anything slower feels sluggish.
- **Hover states should be subtle.** Lift via shadow, not via scaling text or recoloring backgrounds dramatically.
- **No infinite spinners.** Use the paper-plane loader for short waits, skeleton screens for known-shape content, progress indicators for known-duration operations.

---

## 4. State Management Strategy

The reference SMS project uses Redux thunks for everything. This project doesn't, for one specific reason: this app fetches *vastly* more server state than a CRUD admin tool, and almost all of that server state needs caching, refetching, polling, and invalidation. Doing this in Redux thunks means writing the same `loading/error/data` patterns over and over and managing cache invalidation by hand.

**Rule:**

| State type | Tool | Examples |
|---|---|---|
| Synchronous, persisted, global | **Redux Toolkit + Redux Persist** | Auth token, current user, UI prefs (active shade, view mode, drawer state), onboarding step |
| Async, server-derived, cached | **TanStack Query** | Clusters, user shades, profile data, conversations, messages, connection requests, AI match results, matching usage |

Redux Persist whitelist: `['auth', 'ui']`. Onboarding state should persist across reloads but reset on completion.

### 4.1 Redux Slices

#### `authSlice.js`
```js
const initialState = {
  user: null,        // { id, username, email, ... }
  token: null,
  isAuthenticated: false,
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setAuth: (state, action) => {
      state.user = action.payload.user;
      state.token = action.payload.token;
      state.isAuthenticated = true;
    },
    logout: (state) => {
      state.user = null;
      state.token = null;
      state.isAuthenticated = false;
    },
    updateUser: (state, action) => {
      state.user = { ...state.user, ...action.payload };
    },
  },
});
```

#### `uiSlice.js`
```js
const initialState = {
  activeShade: null,                    // null until user unlocks first shade
  viewMode: '3d',                       // '3d' | '2d' | 'list'
  profileDrawer: { open: false, userId: null },
  shadeSwitcherOpen: false,
};
```

#### `onboardingSlice.js`
```js
const initialState = {
  step: 'identity',                     // 'identity' | 'pickShade' | 'fillShade' | 'analyzing' | 'review' | 'complete'
  pickedShade: null,                    // shadeId
  fillMethod: null,                     // 'manual' | 'link'
  pendingShadeId: null,                 // UserShade._id during background analysis
};
```

### 4.2 Store Setup

```js
import { configureStore, combineReducers } from '@reduxjs/toolkit';
import { persistStore, persistReducer } from 'redux-persist';
import storage from 'redux-persist/lib/storage';
import authReducer from './slices/authSlice';
import uiReducer from './slices/uiSlice';
import onboardingReducer from './slices/onboardingSlice';

const persistConfig = {
  key: 'shades',
  storage,
  whitelist: ['auth', 'ui', 'onboarding'],
};

const rootReducer = combineReducers({
  auth: authReducer,
  ui: uiReducer,
  onboarding: onboardingReducer,
});

const persistedReducer = persistReducer(persistConfig, rootReducer);

export const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({ serializableCheck: false }),
});

export const persistor = persistStore(store);
```

---

## 5. API Layer (Axios + TanStack Query)

### 5.1 Axios Client (`redux/axiosClient.js`)

```js
import axios from 'axios';
import toast from 'react-hot-toast';
import { store } from './store';
import { logout } from './slices/authSlice';

const axiosClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

axiosClient.interceptors.request.use((config) => {
  const token = store.getState().auth.token;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

axiosClient.interceptors.response.use(
  (response) => response.data,             // unwrap { success, data, message }
  (error) => {
    const status = error.response?.status;
    const message = error.response?.data?.message || 'Something went wrong';

    if (status === 401) {
      store.dispatch(logout());
      window.location.href = '/login';
    } else if (status === 403) {
      toast.error('You do not have permission for that.');
    } else if (status === 429) {
      toast.error('Too many requests. Try again shortly.');
    }
    return Promise.reject(error);
  }
);

export default axiosClient;
```

### 5.2 Query Client (`api/queryClient.js`)

```js
import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30 * 1000,
      gcTime: 5 * 60 * 1000,
      refetchOnWindowFocus: false,
      retry: 1,
    },
    mutations: {
      retry: 0,
    },
  },
});
```

### 5.3 API Pattern — One File Per Resource

```js
// api/shades.js
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import axiosClient from '../redux/axiosClient';
import toast from 'react-hot-toast';

const shadesApi = {
  listDefinitions: () => axiosClient.get('/shades').then((r) => r.data),
  getMyShades:     () => axiosClient.get('/shades/me').then((r) => r.data),
  fillShade:       ({ shadeId, data }) => axiosClient.post(`/shades/${shadeId}/fill`, data).then((r) => r.data),
  fillFromLink:    ({ shadeId, url }) => axiosClient.post(`/shades/${shadeId}/fill-from-link`, { url }).then((r) => r.data),
  getAnalysisStatus: (shadeId) => axiosClient.get(`/shades/${shadeId}/analysis-status`).then((r) => r.data),
  updateShade:     ({ shadeId, data }) => axiosClient.patch(`/shades/${shadeId}`, data).then((r) => r.data),
  deleteShade:     (shadeId) => axiosClient.delete(`/shades/${shadeId}`).then((r) => r.data),
};

export const useShadeDefinitions = () =>
  useQuery({ queryKey: ['shade-definitions'], queryFn: shadesApi.listDefinitions, staleTime: Infinity });

export const useMyShades = () =>
  useQuery({ queryKey: ['my-shades'], queryFn: shadesApi.getMyShades });

export const useFillShade = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: shadesApi.fillShade,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['my-shades'] });
      toast.success('Shade unlocked');
    },
  });
};

export const useFillFromLink = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: shadesApi.fillFromLink,
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['my-shades'] });
      return data;                           // { jobId, status: 'pending' }
    },
  });
};

export const useShadeAnalysisStatus = (shadeId, enabled = false) =>
  useQuery({
    queryKey: ['shade-analysis-status', shadeId],
    queryFn: () => shadesApi.getAnalysisStatus(shadeId),
    enabled,
    refetchInterval: (query) =>
      query.state.data?.analysisStatus === 'pending' || query.state.data?.analysisStatus === 'analyzing'
        ? 2000
        : false,
  });
```

**Apply this exact pattern for every resource:** raw `*Api` object → `use*` hooks → invalidate related queries on mutation success.

### 5.4 Cluster Fetching

```js
// api/globe.js
import { useQuery, keepPreviousData } from '@tanstack/react-query';

export const useClusters = ({ shade, zoom, bbox }) =>
  useQuery({
    queryKey: ['clusters', shade, zoom, bboxKey(bbox)],
    queryFn: () => globeApi.getClusters({ shade, zoom, bbox }),
    enabled: !!shade && Array.isArray(bbox) && bbox.length === 4,
    staleTime: 30 * 1000,
    placeholderData: keepPreviousData,       // keep prior clusters during refetch (v5)
  });
```

**Crucial:** keep previous data so new clusters load without blanking the globe. **TanStack Query v5** replaced the v4 `keepPreviousData: true` flag with `placeholderData: keepPreviousData` (importing the `keepPreviousData` sentinel); the old flag is a silent no-op in v5. The equivalent `placeholderData: (prev) => prev` also works. The same form is used by `useFeed` in `api/feed.js`.

---

## 6. Routing & Guards

### `router/index.jsx`

```js
import { createBrowserRouter, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import OnboardingGate from './OnboardingGate';
import MainLayout from '../components/layout/MainLayout';

export const router = createBrowserRouter([
  { path: '/login',    element: lazyLoad(() => import('../pages/auth/Login')) },
  { path: '/register', element: lazyLoad(() => import('../pages/auth/Register')) },

  {
    path: '/onboarding',
    element: <ProtectedRoute><OnboardingGate inverse /></ProtectedRoute>,
    children: [{ index: true, element: lazyLoad(() => import('../pages/onboarding')) }],
  },

  {
    path: '/',
    element: <ProtectedRoute><OnboardingGate /><MainLayout /></ProtectedRoute>,
    children: [
      { index: true, element: <Navigate to="/world" /> },
      { path: 'world',                      element: lazyLoad(() => import('../pages/world')) },
      { path: 'me',                         element: lazyLoad(() => import('../pages/me')) },
      { path: 'me/settings',                element: lazyLoad(() => import('../pages/me/Settings')) },
      { path: 'shades/:shadeId/unlock',     element: lazyLoad(() => import('../pages/shades/UnlockShade')) },
      { path: 'shades/:shadeId/edit',       element: lazyLoad(() => import('../pages/shades/EditShade')) },
      { path: 'u/:username',                element: lazyLoad(() => import('../pages/profile/PublicProfile')) },
      { path: 'connections',                element: lazyLoad(() => import('../pages/connections')) },
      { path: 'conversations',              element: lazyLoad(() => import('../pages/conversations')) },
      { path: 'conversations/:id',          element: lazyLoad(() => import('../pages/conversations/Conversation')) },
      { path: 'matching/:shadeId',          element: lazyLoad(() => import('../pages/matching')) },
    ],
  },
]);
```

### `ProtectedRoute.jsx` — auth guard

```js
const ProtectedRoute = ({ children }) => {
  const { token } = useSelector((state) => state.auth);
  if (!token) return <Navigate to="/login" replace />;
  return children;
};
```

### `OnboardingGate.jsx` — redirect to /onboarding if no shade unlocked

```js
const OnboardingGate = ({ inverse = false, children }) => {
  const { user } = useSelector((state) => state.auth);
  const hasUnlocked = (user?.unlockedShades?.length || 0) > 0;

  if (!inverse && !hasUnlocked) return <Navigate to="/onboarding" replace />;
  if (inverse && hasUnlocked)   return <Navigate to="/world" replace />;
  return children || <Outlet />;
};
```

---

## 7. The Globe Architecture

The 3D globe is the signature feature. Architecturally it's the most complex piece of the frontend because it mixes imperative Three.js with declarative React. This section covers exactly how to keep that manageable.

### 7.1 Library Choice

**`react-globe.gl`** (built on three-globe / Three.js) handles:
- Globe sphere + countries from GeoJSON polygons
- Points layer for clusters and user dots
- HTML elements layer for cluster labels
- Hex polygon layer for the faceted continent look
- Auto-rotate
- Programmatic camera control
- Click handlers

When `react-globe.gl` isn't enough, drop down to its underlying Three.js scene via the imperative ref API.

### 7.2 Globe Theme (`globe/theme/globeTokens.js`)

```js
export const GLOBE_TOKENS = {
  // Sphere
  globeColor:        '#B0B6F9',     // periwinkle-300 (water)
  backgroundColor:   'rgba(0, 0, 0, 0)',
  atmosphereColor:   '#959CD5',     // periwinkle-400
  atmosphereAltitude: 0.15,

  // Continents (extruded GeoJSON polygons)
  continentColor:    '#A8D5BA',     // sage-300
  continentSideColor:'#88BC9C',     // sage-400
  continentStrokeColor: 'rgba(0, 0, 0, 0)',
  continentAltitude: 0.005,         // very subtle lift

  // Country borders (line layer at higher zoom)
  countryBorderColor:'rgba(81, 90, 117, 0.3)',
  countryBorderWidth: 0.5,

  // User dots
  dotColor:          '#FF8B73',     // coral-400
  dotRadius:         0.4,
  clusterDotColor:   '#FF8B73',
  clusterDotScale:   (count) => 0.4 + Math.log(count + 1) * 0.3,

  // Labels (HTML elements layer)
  labelBackground:   '#FAF8F3',     // cream-50
  labelTextColor:    '#2C3344',
  labelBorder:       'rgba(149, 156, 213, 0.2)',
};
```

### 7.3 `GlobeScene.jsx` — the React wrapper

```jsx
import Globe from 'react-globe.gl';
import { useRef, useEffect, useMemo } from 'react';
import countriesGeo from '../assets/geo/countries-110m.json';
import { GLOBE_TOKENS } from './theme/globeTokens';
import { useClusters } from '../api/globe';
import { useGlobeViewport } from './hooks/useGlobeViewport';
import { useClusterShuffle } from './hooks/useClusterShuffle';
import { useGlobeControls } from './hooks/useGlobeControls';

const GlobeScene = ({ activeShade, onDotClick }) => {
  const globeRef = useRef();

  const { zoom, bbox, onViewportChange } = useGlobeViewport(globeRef);
  const { data: clusters = [] } = useClusters({ shade: activeShade, zoom, bbox });
  const labels = useClusterShuffle(clusters);
  useGlobeControls(globeRef);

  const pointsData = useMemo(
    () => clusters.map((c) => ({
      lat: c.centroid.lat,
      lng: c.centroid.lng,
      count: c.count,
      currentLabel: labels[c.id],
      raw: c,
    })),
    [clusters, labels]
  );

  return (
    <Globe
      ref={globeRef}
      globeImageUrl={null}                    // No texture — we want flat color
      backgroundColor={GLOBE_TOKENS.backgroundColor}
      showAtmosphere
      atmosphereColor={GLOBE_TOKENS.atmosphereColor}
      atmosphereAltitude={GLOBE_TOKENS.atmosphereAltitude}

      polygonsData={countriesGeo.features}
      polygonCapColor={() => GLOBE_TOKENS.continentColor}
      polygonSideColor={() => GLOBE_TOKENS.continentSideColor}
      polygonStrokeColor={() => GLOBE_TOKENS.countryBorderColor}
      polygonAltitude={GLOBE_TOKENS.continentAltitude}

      pointsData={pointsData}
      pointColor={() => GLOBE_TOKENS.dotColor}
      pointAltitude={0.01}
      pointRadius={(p) => GLOBE_TOKENS.clusterDotScale(p.count)}
      onPointClick={(p) => onDotClick(p.raw)}

      htmlElementsData={pointsData}
      htmlElement={(p) => buildLabelEl(p)}    // see §7.4

      onZoom={onViewportChange}
    />
  );
};
```

### 7.4 Cluster Label Shuffle (`globe/hooks/useClusterShuffle.js`)

Per-cluster phase offset so flips never synchronise (per `PRODUCT.md` §4.4).

**Two anti-loop rules** (the naive version causes "Maximum update depth exceeded"):

1. **Don't key the effect on `clusters` directly.** TanStack Query returns a new array reference on every refetch even when contents are identical. Build a stable string from `id + labels` and use that as the dep instead. Read the live clusters via a ref inside the tick.
2. **Tick must skip setState when nothing changed.** Compare the new labels object to the previous via shallow equality and only publish when at least one entry differs. Without this guard the 500ms ticker re-renders the parent every half-second forever.

```js
import { useEffect, useMemo, useRef, useState } from 'react';

const shallowEq = (a, b) => {
  if (a === b) return true;
  if (!a || !b) return false;
  const ka = Object.keys(a);
  if (ka.length !== Object.keys(b).length) return false;
  for (const k of ka) if (a[k] !== b[k]) return false;
  return true;
};

export const useClusterShuffle = (clusters) => {
  const [labels, setLabels] = useState({});
  const offsetsRef = useRef({});
  const labelsRef  = useRef({});

  const depKey = useMemo(
    () => (clusters || []).map((c) => `${c.id}:${(c.labels || []).join('|')}`).join(';'),
    [clusters],
  );

  const clustersRef = useRef(clusters);
  clustersRef.current = clusters;

  useEffect(() => {
    if (!depKey) {
      if (Object.keys(labelsRef.current).length) {
        labelsRef.current = {};
        setLabels({});
      }
      return undefined;
    }

    (clustersRef.current || []).forEach((c) => {
      if (offsetsRef.current[c.id] === undefined) {
        offsetsRef.current[c.id] = Math.random() * 4000;        // 0–4s phase offset
      }
    });

    const tick = () => {
      const now = Date.now();
      const next = {};
      (clustersRef.current || []).forEach((c) => {
        const dwell = 8000 + (String(c.id).charCodeAt(0) % 5) * 1000;   // 8–12s, deterministic
        const phase = offsetsRef.current[c.id] || 0;
        const pool  = c.labels?.length ? c.labels : [String(c.count)];
        const slot  = Math.floor((now + phase) / dwell);
        next[c.id]  = pool[((slot % pool.length) + pool.length) % pool.length];
      });
      if (!shallowEq(labelsRef.current, next)) {
        labelsRef.current = next;
        setLabels(next);
      }
    };

    tick();
    const interval = setInterval(tick, 500);
    return () => clearInterval(interval);
  }, [depKey]);

  return labels;
};
```

### 7.4a Geographic Place Labels — LOD (`globe/geoLabels.js`)

Separate from the cluster labels above, the globe carries a layer of **geographic** place names that change with zoom — the named landmarks that orient the user. This uses react-globe.gl's native `labelsData` layer (`labelText` / `labelLat` / `labelLng` / `labelSize` / `labelColor` / `labelAltitude`) with `labelsTransitionDuration` (~400ms) so band changes cross-fade.

**Three static sources, no API:**

| Kind | Source | Name | Centroid | Rank |
|---|---|---|---|---|
| Country | `assets/geo/countries-110m.json` (already loaded) | `properties.name` | `d3-geo` `geoCentroid` (+ a few overrides) | polygon `geoArea` (biggest first) |
| State | `assets/geo/states.ne50m.json` | Natural Earth `name` | precomputed | NE `scalerank` |
| City | `assets/geo/cities.ne50m.json` | Natural Earth `NAME` | the point itself | NE `SCALERANK` / `LABELRANK` |

The two Natural Earth slim assets (1:50m admin-1 states + populated places) are **precomputed**, not shipped raw: `scripts/generateGeoLabels.mjs` fetches the NE GeoJSON and emits `{ name, lat, lng, rank }` records (~100 KB total vs ~5.6 MB of raw polygon geometry we don't need). The NE 50m admin-1 set only covers provinces for the nine largest countries by design; everywhere else the worldwide city layer fills in.

**LOD bands** (reuse the zoom 0–5 scale from §7.5):

| zoom | labels shown |
|---|---|
| 0–1 | country names |
| 2 | major states + top cities (lowest scalerank) + a few countries (fading context) |
| 3 | states + mid-scalerank cities |
| 4–5 | cities + smaller localities (higher scalerank); light state context at 4 |

`buildPlaceLabels(zoom)` swaps the dataset per band; the dataset change is what `labelsTransitionDuration` cross-fades. Each band's composition is capped so the total never exceeds **~90 labels** (the perf cap, §7.7), dropping the least important first. `GlobeScene` consumes it via `const placeLabels = useMemo(() => buildPlaceLabels(zoom), [zoom])`, with module-level `labelColorAccessor` / `labelSizeAccessor` that pick a per-kind tier (country = lightest/largest context text, city = most solid) from `globeTokens.placeLabel`.

### 7.4b Deep-Zoom Shade Markers (`globe/layers/labelsLayer.js` → `buildMarkerCard`)

At **zoom ≥ 4** (res7/res9), each cluster renders as a richer, **tappable** card instead of the bare dot + rotating pill. The card shows **shade content only** — the cluster's representative label from its `labels`/label pool (top artist, film, book, hobby, or the mood word). It **never** shows a username or avatar; identity appears only after the tap opens the ProfileDrawer (PRODUCT §2.3, §8.4).

- The HTML layer (`htmlElementsData`) is shared with the pill layer. `GlobeScene` adds a `deep` flag (`zoom >= 4`) to each `htmlPointsData` datum **and to the memo deps**, so crossing the boundary changes the data identity and react-globe.gl rebuilds the nodes (pill ↔ card). `labels` stays out of those deps so the shuffle never triggers a rebuild.
- `buildMarkerCard` returns an outer positioner (translate above the point) wrapping an inner card; the scale-in animates the **inner** card via Framer Motion's imperative `animate()` so the outer translate is never clobbered. The text span keeps the `.lbl-text` contract so `updateTextInElement` can still rotate a small multi-cluster's entries in place.
- **Tap behaviour** routes through the same `handlePointClick` (reached via a ref so the stable factory needn't change): if the cluster carries a `userId` (singletons at deep zoom only — see BACKEND §11.3) it opens that profile; otherwise it zooms the camera in toward the cluster centroid.
- Below zoom 4, the existing dot + rotating shade label (§7.4 `useClusterShuffle`) is unchanged.

### 7.5 Viewport Tracking (`globe/hooks/useGlobeViewport.js`)

`react-globe.gl`'s `onZoom` callback fires on **every** camera frame, including during auto-rotate — that's once per ~16 ms. A naive `setState` per fire causes "Maximum update depth exceeded" because each setState re-renders the world view, which re-mounts the Globe, which fires onZoom on the new mount's first frame, and so on.

**The hook MUST guard meaningless updates.** Two layers:

1. **Equality check** — compute the candidate `{ zoom, bbox }`, compare against the previously emitted value via a ref. If `zoom` is unchanged AND all four bbox corners are within 0.5° of their previous values, drop the update on the floor.
2. **Throttle** — when a meaningful update is detected, schedule at most one `setState` every 300 ms via a `setTimeout` ref. Don't use the `useDebounce(state, …)` pattern — that still fires setState every onZoom call, just delays the visible state.

```js
import { useCallback, useRef, useState } from 'react';
import { altitudeToZoom, computeBbox } from '../../utils/globeMath';

const BBOX_TOL_DEG = 0.5;
const isSameViewport = (a, b) => {
  if (!a || !b || a.zoom !== b.zoom) return false;
  for (let i = 0; i < 4; i++) if (Math.abs(a.bbox[i] - b.bbox[i]) > BBOX_TOL_DEG) return false;
  return true;
};

export const useGlobeViewport = (globeRef) => {
  const [state, setState] = useState({ zoom: 0, bbox: [-180, -85, 180, 85] });
  const emittedRef = useRef(state);
  const pendingRef = useRef(null);
  const timerRef   = useRef(null);

  const onViewportChange = useCallback((pov) => {
    if (!pov || typeof pov.altitude !== 'number') return;
    const next = {
      zoom: altitudeToZoom(pov.altitude),
      bbox: computeBbox(pov.lat, pov.lng, pov.altitude) || [-180, -85, 180, 85],
    };
    if (isSameViewport(emittedRef.current, next)) { pendingRef.current = null; return; }
    pendingRef.current = next;

    if (timerRef.current) return;
    timerRef.current = setTimeout(() => {
      timerRef.current = null;
      const flush = pendingRef.current;
      pendingRef.current = null;
      if (!flush || isSameViewport(emittedRef.current, flush)) return;
      emittedRef.current = flush;
      setState(flush);
    }, 300);
  }, []);

  return { zoom: state.zoom, bbox: state.bbox, onViewportChange };
};
```

**Altitude → zoom mapping** (`utils/globeMath.js`; must match the backend's `ZOOM_TO_H3` integers and BACKEND §11.6 cell-area guard). The library default altitude (~2.5) must land inside zoom 0:

| altitude     | zoom | scale                  |
|--------------|------|------------------------|
| > 1.8        | 0    | globe view             |
| 1.0 – 1.8    | 1    | continent              |
| 0.5 – 1.0    | 2    | large country          |
| 0.25 – 0.5   | 3    | country / state        |
| 0.12 – 0.25  | 4    | city                   |
| < 0.12       | 5    | locality (max zoom)    |

**bbox span** is approximately `altitude × 60°`, centred on `(lat, lng)`, longitude widened by `1/cos(lat)` near the poles, then clamped by a per-zoom half-span cap so a wide bbox at a deep zoom never blows past the backend's cell guard. The invariant: as `zoom` rises, span shrinks. At zoom 5, span < ~2°. Sending zoom=5 with a wide bbox is treated as an empty viewport by the backend (BACKEND §11.6).

**Zoom hysteresis (dead-band).** Mapping altitude to an integer zoom with hard thresholds makes the zoom flip the instant the camera crosses a boundary — and each flip changes the H3 resolution, which recomputes the entire cluster set. Near a boundary, tiny camera wobble (or auto-rotate jitter) flip-flops the zoom and the dots flicker between country and state clustering. `altitudeToZoomHysteretic(altitude, prevZoom)` adds a ±8% dead-band around each boundary: a level only flips **down** once altitude drops below `boundary·0.92` and only flips back **up** once it rises above `boundary·1.08`; between those it holds the current zoom. Fast multi-level zooms still pass straight through (altitude lands clear of the adjacent band). `useGlobeViewport` feeds it the last *emitted* zoom as the reference, so the dead-band composes with — and does not replace — the §7.5 equality check and the 500 ms throttle.

Cross-reference §7.7 — these guards are the single biggest contributor to staying inside the perf budget for the globe.

### 7.6 Auto-Rotate (`globe/hooks/useGlobeControls.js`)

```js
export const useGlobeControls = (globeRef) => {
  useEffect(() => {
    if (!globeRef.current) return;
    const controls = globeRef.current.controls();
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.3;
    controls.enableDamping = true;
    controls.dampingFactor = 0.1;

    let idleTimer;
    const onUserInteraction = () => {
      controls.autoRotate = false;
      clearTimeout(idleTimer);
      idleTimer = setTimeout(() => { controls.autoRotate = true; }, 10000);
    };

    controls.addEventListener('start', onUserInteraction);
    return () => controls.removeEventListener('start', onUserInteraction);
  }, [globeRef]);
};
```

### 7.7 Performance Rules for Globe

- **Never re-create the GeoJSON country data on each render.** Import once at module level. The same applies to the precomputed place-label assets (`assets/geo/states.ne50m.json`, `assets/geo/cities.ne50m.json`) — imported once; country centroids are computed once at module load in `geoLabels.js`.
- **`useMemo` aggressively** for `pointsData` and label maps.
- **`placeholderData: keepPreviousData`** on cluster queries (see §5.4) to avoid blanking the globe on pan. (Not the v4 `keepPreviousData: true` flag, which is a no-op in v5.)
- **Don't put thousands of dots at globe zoom.** Backend pre-clusters; frontend just renders what's returned (typically 50–200 cluster dots max at any zoom).
- **Cap cluster label HTML elements at ~80** (`selectTopForLabels`); drop the smallest clusters first. **Cap geographic place labels at ~90** (`buildPlaceLabels`); drop the least important first (country by area, state/city by Natural Earth rank).
- **Keep imperative globe HTML nodes out of the React tree.** Marker cards and label pills are built with raw DOM in `layers/labelsLayer.js` and positioned by react-globe.gl; their scale-in uses Framer Motion's imperative `animate()` (not `<motion.*>` components, which can't wrap nodes the globe owns).
- **Lazy-load** the entire `globe/` directory via `React.lazy` so the globe bundle doesn't load on the auth pages.

---

## 8. The 2D Map View

Stylised flat-map alternative. Same data, different render. Same click handlers.

### 8.1 Library Choice

**D3 + custom SVG.** Not a generic tile-based map library — those fight the stylised atlas look. D3 gives full control over projection, country fills, and label rendering. (The MapLibre + MapTiler stack from §3.5 is reserved for the LocationPicker, which needs interactive panning + real geocoding; the 2D world view is purely a stylised render of the same cluster data.)

### 8.2 `Map2DScene.jsx` Structure

```jsx
import * as d3 from 'd3';
import { geoNaturalEarth1, geoPath } from 'd3-geo';
import countriesGeo from '../assets/geo/countries-110m.json';
import { useClusters } from '../api/globe';

const Map2DScene = ({ activeShade, onDotClick }) => {
  const svgRef = useRef();
  const { zoom, bbox, onViewportChange } = useMap2DViewport(svgRef);
  const { data: clusters = [] } = useClusters({ shade: activeShade, zoom, bbox });

  const projection = useMemo(() => geoNaturalEarth1().fitSize([width, height], countriesGeo), [width, height]);
  const path = useMemo(() => geoPath().projection(projection), [projection]);

  return (
    <svg ref={svgRef} className="w-full h-full bg-periwinkle-50">
      <g className="countries">
        {countriesGeo.features.map((f) => (
          <path key={f.id} d={path(f)} className="fill-sage-300 stroke-slate-400/30 stroke-1" />
        ))}
      </g>
      <g className="clusters">
        {clusters.map((c) => {
          const [x, y] = projection([c.centroid.lng, c.centroid.lat]);
          return (
            <g key={c.id} transform={`translate(${x}, ${y})`} onClick={() => onDotClick(c)}>
              <circle r={4 + Math.log(c.count + 1) * 2} className="fill-coral-400" />
              <text y={-12} className="fill-slate-800 text-xs">{c.currentLabel}</text>
            </g>
          );
        })}
      </g>
    </svg>
  );
};
```

The label shuffle hook from §7.4 is reused for the 2D view — same data flow.

### 8.3 Zoom + Pan

Use `d3-zoom` to handle pan/zoom on the SVG. Translate D3 zoom level to the same `zoom` integer scale the backend expects.

---

## 9. The Shade Registry (Frontend)

Mirrors the backend's shade registry (`BACKEND_ARCHITECTURE.md` §8). The frontend registry maps each shade to its UI components.

### `shades/registry.js`

```js
import * as Music   from './music';
import * as Cinema  from './cinema';
import * as Books   from './books';
import * as Hobbies from './hobbies';
import * as Mood    from './mood';

export const shadeRegistry = {
  music:   {
    id: 'music', name: 'Music', icon: Music.MusicIcon,
    FillForm: Music.MusicFillForm,
    // No LinkInput — Spotify's Nov 2024 / Feb 2026 policy changes locked
    // new Client Credentials apps out of /v1/playlists/*, so the playlist-URL
    // flow was retired. The fill form uses AutocompleteInput with
    // source="spotify-artists" to keep Spotify-powered discovery for users.
    Card: Music.MusicCard,
    hasExternalLink: false,
    aiMatchEnabled: true,
    accentColor: 'periwinkle',
  },
  cinema:  { id: 'cinema', name: 'Cinema', icon: Cinema.CinemaIcon, FillForm: Cinema.CinemaFillForm, LinkInput: Cinema.CinemaLinkInput, Card: Cinema.CinemaCard, hasExternalLink: true, externalLinkLabel: 'Letterboxd username', aiMatchEnabled: true, accentColor: 'coral' },
  books:   { id: 'books', name: 'Books', icon: Books.BooksIcon, FillForm: Books.BooksFillForm, LinkInput: Books.BooksLinkInput, Card: Books.BooksCard, hasExternalLink: true, externalLinkLabel: 'Goodreads RSS URL', aiMatchEnabled: true, accentColor: 'sage' },
  hobbies: { id: 'hobbies', name: 'Hobbies & Travel', icon: Hobbies.HobbiesIcon, FillForm: Hobbies.HobbiesFillForm, Card: Hobbies.HobbiesCard, hasExternalLink: false, aiMatchEnabled: false, accentColor: 'sage' },
  mood:    { id: 'mood', name: 'Mood', icon: Mood.MoodIcon, FillForm: Mood.MoodFillForm, Card: Mood.MoodCard, hasExternalLink: false, aiMatchEnabled: false, accentColor: 'coral' },
};

export const SHADE_IDS = Object.keys(shadeRegistry);
```

**Rule:** any code that renders shade-specific UI must go through `shadeRegistry[shadeId]`. Never `if (shadeId === 'music')` in the rest of the app.

### Example: Shade Switcher

```jsx
const ShadeSwitcher = () => {
  const activeShade = useSelector((s) => s.ui.activeShade);
  const { data: myShades = [] } = useMyShades();
  const unlockedSet = new Set(myShades.map((s) => s.shade));
  const dispatch = useDispatch();

  return (
    <div className="flex gap-2">
      {SHADE_IDS.map((id) => {
        const shade = shadeRegistry[id];
        const unlocked = unlockedSet.has(id);
        const Icon = shade.icon;
        return (
          <button
            key={id}
            onClick={() => unlocked ? dispatch(setActiveShade(id)) : navigate(`/shades/${id}/unlock`)}
            className={cx('pill', activeShade === id && 'bg-periwinkle-400 text-white', !unlocked && 'opacity-50')}
          >
            <Icon className="w-4 h-4" />
            {shade.name}
            {!unlocked && <Lock className="w-3 h-3" />}
          </button>
        );
      })}
    </div>
  );
};
```

---

## 10. Form Pattern (React Hook Form + Yup)

Identical pattern to the reference SMS project.

### Validation Schema Example (`validation/shadeSchemas/musicSchema.js`)

```js
import * as yup from 'yup';

export const musicSchema = yup.object().shape({
  artists: yup.array().of(yup.string().max(100)).min(1, 'Add at least one artist').required(),
  songs: yup.array().of(yup.string().max(150)).max(20).optional(),
  genres: yup.array().of(yup.string()).min(1, 'Pick at least one genre').required(),
  moodDescription: yup.string().max(200).optional(),
});
```

### Form Component Example

```jsx
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import { musicSchema } from '../../validation/shadeSchemas/musicSchema';

export const MusicFillForm = ({ defaultValues, onSubmit, loading }) => {
  const { control, handleSubmit, formState: { errors, isValid } } = useForm({
    resolver: yupResolver(musicSchema),
    defaultValues: defaultValues || { artists: [], songs: [], genres: [], moodDescription: '' },
    mode: 'onChange',
  });

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Controller name="artists" control={control}
        render={({ field }) => <AutocompleteInput {...field} source="spotify-artists" label="Top artists" error={errors.artists} />} />
      <Controller name="genres" control={control}
        render={({ field }) => <TagInput {...field} options={MUSIC_GENRES} label="Genres" error={errors.genres} />} />
      <Controller name="moodDescription" control={control}
        render={({ field }) => <TextInput {...field} label="In one line, what's your music about?" maxLength={200} />} />
      <button type="submit" className="btn-primary w-full" disabled={!isValid || loading}>
        {loading ? 'Saving…' : 'Unlock Music'}
      </button>
    </form>
  );
};
```

**All forms use `mode: 'onChange'`** for real-time validation, same as the reference.

---

## 11. Onboarding Flow

State machine driven by `onboardingSlice`. Coordinator at `pages/onboarding/index.jsx` reads `step` and renders the appropriate step component.

```jsx
const Onboarding = () => {
  const step = useSelector((s) => s.onboarding.step);

  return (
    <AnimatePresence mode="wait">
      <motion.div key={step} {...PAGE_TRANSITION}>
        {step === 'identity'   && <IdentityStep />}
        {step === 'pickShade'  && <PickShadeStep />}
        {step === 'fillShade'  && <FillShadeStep />}
        {step === 'analyzing'  && <AnalyzingStep />}
        {step === 'review'     && <ReviewStep />}
        {step === 'complete'   && <CompleteStep />}
      </motion.div>
    </AnimatePresence>
  );
};
```

Step transitions are pure dispatches:

```js
dispatch(setOnboardingStep('pickShade'));
dispatch(setPickedShade('music'));
dispatch(setFillMethod('link'));
dispatch(setPendingShadeId(jobId));
```

The `AnalyzingStep` polls `useShadeAnalysisStatus` and auto-advances to `review` when `analysisStatus === 'ready'`.

`CompleteStep` dispatches `resetOnboarding()` and navigates to `/world`.

---

## 12. The Profile Drawer

Triggered by tapping a single user dot on the globe or a list entry. Slides up on mobile, slides in from the right on desktop. Shows shade cards using the registry.

```jsx
const ProfileDrawer = () => {
  const { open, userId } = useSelector((s) => s.ui.profileDrawer);
  const isMobile = useWindowSize().width < 768;
  const Container = isMobile ? BottomDrawer : SideDrawer;

  const { data: profile } = usePublicProfile(userId, { enabled: !!userId });

  return (
    <Container open={open} onClose={() => dispatch(closeProfileDrawer())}>
      {!profile ? <Loader /> : (
        <>
          <header className="flex items-center gap-3 mb-6">
            <Avatar src={profile.avatar?.url} size="lg" />
            <div>
              <h2 className="text-xl font-bold text-slate-800">{profile.username}</h2>
              <LocationLabel placeName={profile.locationPlaceName} />
            </div>
          </header>

          <div className="space-y-4 mb-6">
            {profile.shades.map((shadeData) => {
              const ShadeCard = shadeRegistry[shadeData.shade].Card;
              return <ShadeCard key={shadeData.shade} data={shadeData.data} />;
            })}
          </div>

          {profile.connectionStatus === 'connected' && profile.socialHandles && (
            <SocialHandlesList handles={profile.socialHandles} />
          )}

          <ProfileActions profile={profile} />
        </>
      )}
    </Container>
  );
};
```

**Visibility logic** is server-side per `BACKEND_ARCHITECTURE.md` §6.1. The frontend just renders what comes back. If `socialHandles` is undefined on the response, don't show them.

---

## 13. Messaging UI

Conversation list + single conversation. Polling-based per `PRODUCT.md` §4.8.

### `Conversation.jsx`

```jsx
const Conversation = () => {
  const { id } = useParams();
  const { data: messages = [] } = useMessages(id, { refetchInterval: 10000 });
  const { mutate: sendMessage } = useSendMessage(id);
  const composerRef = useRef();

  return (
    <div className="flex flex-col h-full">
      <header className="...">{/* other user info */}</header>

      <div className="flex-1 overflow-y-auto scrollbar-soft p-4 space-y-2">
        {messages.map((m) => <MessageBubble key={m._id} message={m} />)}
      </div>

      <MessageComposer ref={composerRef} onSend={sendMessage} />
    </div>
  );
};
```

**Optimistic send:**

```js
export const useSendMessage = (conversationId) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body) => messagingApi.send({ conversationId, body }),
    onMutate: async (body) => {
      await qc.cancelQueries({ queryKey: ['messages', conversationId] });
      const previous = qc.getQueryData(['messages', conversationId]);
      const optimistic = { _id: `temp-${Date.now()}`, body, senderId: 'self', createdAt: new Date().toISOString(), pending: true };
      qc.setQueryData(['messages', conversationId], (old = []) => [...old, optimistic]);
      return { previous };
    },
    onError: (err, body, ctx) => qc.setQueryData(['messages', conversationId], ctx.previous),
    onSettled: () => qc.invalidateQueries({ queryKey: ['messages', conversationId] }),
  });
};
```

---

## 14. AI Match UI

Available only on Music, Cinema, Books shades. Lives at `/matching/:shadeId`.

```jsx
const Matching = () => {
  const { shadeId } = useParams();
  const { data: usage } = useMatchingUsage();
  const { mutate: runMatch, data: results, isPending } = useRunMatch(shadeId);

  const shadeUsage = usage?.[shadeId] || { used: 0, limit: 5, remaining: 5 };

  return (
    <div className="card-soft">
      <h1 className="text-2xl font-bold mb-2">Find your people in {shadeRegistry[shadeId].name}</h1>
      <p className="text-slate-600 mb-4">
        {shadeUsage.remaining} of {shadeUsage.limit} uses left this week.
      </p>

      <button
        className="btn-coral"
        disabled={shadeUsage.remaining === 0 || isPending}
        onClick={() => runMatch()}
      >
        {isPending ? 'Searching…' : 'Find matches'}
      </button>

      <div className="mt-6 space-y-3">
        {results?.map((user) => <MatchResultCard key={user._id} user={user} shade={shadeId} />)}
      </div>
    </div>
  );
};
```

The `useRunMatch` mutation hits `POST /matching/:shadeId`. On 429 (rate limit), the axios interceptor already toasts; we just disable the button when `remaining === 0` to prevent it.

---

## 15. Animation Principles

All non-globe animations via Framer Motion. Keep them gentle.

### Reusable Variants (`utils/animationVariants.js`)

```js
export const PAGE_TRANSITION = {
  initial: { opacity: 0, y: 8 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: -8 },
  transition: { duration: 0.3, ease: 'easeOut' },
};

export const DRAWER_SLIDE = {
  initial: { x: '100%' },
  animate: { x: 0 },
  exit:    { x: '100%' },
  transition: { type: 'spring', stiffness: 300, damping: 30 },
};

export const BOTTOM_DRAWER_SLIDE = {
  initial: { y: '100%' },
  animate: { y: 0 },
  exit:    { y: '100%' },
  transition: { type: 'spring', stiffness: 300, damping: 30 },
};

export const FADE_IN = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  transition: { duration: 0.2 },
};

export const LABEL_SWAP = {
  initial: { opacity: 0, scale: 0.95 },
  animate: { opacity: 1, scale: 1 },
  exit:    { opacity: 0, scale: 0.95 },
  transition: { duration: 0.4 },
};
```

### The Paper Plane Loader (signature)

`components/feedback/Loader.jsx` renders an SVG paper plane drifting via the Tailwind keyframe `paper-drift`. Reuse this everywhere a spinner would normally go. **Never use a circular spinner.**

---

## 16. Performance Rules

- **Lazy-load** every route via `React.lazy`
- **Lazy-load** the entire `globe/` and `map2d/` directories — they're heavy
- **`useMemo`** for expensive derived state (cluster computations, filtered lists)
- **`useCallback`** only when passing callbacks to memoized children
- **TanStack Query `keepPreviousData`** on cluster + feed queries to avoid flicker
- **Debounce viewport changes** by 300ms before triggering cluster fetches
- **Throttle scroll handlers** to 60fps via rAF
- **Never re-import GeoJSON** in render bodies — top-level imports only
- **Avatar images** lazy-loaded via `loading="lazy"` and served via CDN with width-based variants
- **Bundle target:** main bundle (auth + onboarding) under 250KB gzipped; globe lazy chunk under 600KB gzipped

---

## 17. Core Coding Rules (Non-Negotiable)

### DO

- New routes → `src/pages/<feature>/` with route-local components in `components/`
- Shared UI → `src/components/`
- Shade-specific UI → `src/shades/<shade>/`
- Globe-specific code → `src/globe/`
- API calls → `src/api/<resource>.js` with TanStack Query hooks
- Client state → Redux slice in `src/redux/slices/`
- Validation schemas → `src/validation/`
- Always reuse existing components before writing new ones
- All forms use `mode: 'onChange'`
- All submit buttons `disabled={!isValid || loading}`
- All shade-specific UI goes through `shadeRegistry`
- Use `react-hot-toast` for ephemeral feedback
- Use `ConfirmDialog` for destructive actions

### DO NOT

- Put API logic in components — it goes in `api/` hooks
- Use Redux for server state — use TanStack Query
- Push transient UI state into Redux unless it must persist or be globally accessible
- Use TypeScript
- Hardcode shade IDs in conditionals outside the registry
- Mutate Three.js objects directly without going through the globe hooks
- Use any spinner that isn't the paper-plane loader
- Use red for non-error states
- Use emojis in UI strings
- Add exclamation marks to UI copy
- Reach into `react-globe.gl` internals without isolating that code in `globe/hooks/`
- Use `useEffect` for derived state — use `useMemo`

### Naming Conventions

| Item | Convention | Example |
|---|---|---|
| Components | PascalCase | `MusicFillForm.jsx`, `ProfileDrawer.jsx` |
| Hooks | camelCase + `use` | `useClusters.js`, `useGlobeViewport.js` |
| Redux slices | camelCase | `uiSlice.js` |
| API hooks | camelCase + `use` | `useMyShades`, `useSendMessage` |
| Validation schemas | camelCase | `musicSchema.js` |
| Folder names | camelCase | `shades/music/` |
| Route paths | kebab-case | `/shades/:shadeId/unlock`, `/conversations/:id` |
| Tailwind tokens | already kebab via JIT | `bg-periwinkle-400`, `rounded-soft-sm` |

### Import Order

```js
// 1. React core
import { useState, useEffect, useRef, useMemo } from 'react';

// 2. Third-party
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { motion } from 'framer-motion';

// 3. Redux + API hooks
import { useSelector, useDispatch } from 'react-redux';
import { setActiveShade } from '../../redux/slices/uiSlice';
import { useMyShades } from '../../api/shades';

// 4. Shared components
import PrimaryButton from '../../components/buttons/PrimaryButton';

// 5. Feature-local / shade registry
import { shadeRegistry } from '../../shades/registry';

// 6. Utils, hooks, validation
import { PAGE_TRANSITION } from '../../utils/animationVariants';
```

---

## 18. Layout Architecture

Different from the reference. There's no fixed sidebar — the world view is full-bleed with floating UI overlaid on the globe.

```
┌────────────────────────────────────────────────────────────────┐
│ Browser Window                                                 │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ TopBar (floating, semi-transparent on globe)               │ │
│ │ [Logo]  [ShadeSwitcher]  [ViewToggle 3D/2D/List]  [Avatar] │ │
│ └────────────────────────────────────────────────────────────┘ │
│                                                                │
│                                                                │
│                  ┌───────────────────────┐                     │
│                  │                       │                     │
│                  │    3D GLOBE / 2D /    │                     │
│                  │     LIST CONTENT      │                     │
│                  │                       │                     │
│                  └───────────────────────┘                     │
│                                                                │
│                                                                │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ Bottom Drawer (mobile) for profile / open conversations    │ │
│ └────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

On `/me`, `/connections`, `/conversations`, etc., the layout switches to a more traditional centered content area with the same `TopBar`. The globe is hidden on those routes.

---

## 19. Environment Variables

```
VITE_API_URL=http://localhost:5000/api/v1
VITE_MAPTILER_API_KEY=your_maptiler_key_here              # MapLibre needs this to fetch vector tile styles (geocoding goes via backend)
VITE_S3_PUBLIC_BASE=https://shades-uploads.s3.ap-south-1.amazonaws.com
```

All env vars must be prefixed with `VITE_`. Access via `import.meta.env.VITE_*`.

---

## 20. Recommended Packages

```json
{
  "dependencies": {
    "react": "^19.x",
    "react-dom": "^19.x",
    "react-router-dom": "^6.x",
    "@reduxjs/toolkit": "^2.x",
    "react-redux": "^9.x",
    "redux-persist": "^6.x",
    "@tanstack/react-query": "^5.x",
    "@tanstack/react-query-devtools": "^5.x",
    "axios": "^1.x",
    "react-hook-form": "^7.x",
    "@hookform/resolvers": "^3.x",
    "yup": "^1.x",
    "react-hot-toast": "^2.x",
    "framer-motion": "^11.x",
    "lucide-react": "^0.400.x",
    "react-globe.gl": "^2.x",
    "three": "^0.160.x",
    "d3": "^7.x",
    "d3-geo": "^3.x",
    "topojson-client": "^3.x",
    "clsx": "^2.x"
  },
  "devDependencies": {
    "vite": "^5.x",
    "@vitejs/plugin-react": "^4.x",
    "tailwindcss": "^3.x",
    "postcss": "^8.x",
    "autoprefixer": "^10.x"
  }
}
```

---

## 21. Scripts

```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "lint": "eslint src --ext .js,.jsx"
  }
}
```

---

*All AI agents working on this codebase must read this file before generating any frontend code. Product rules live in `PRODUCT.md`; backend contracts live in `BACKEND_ARCHITECTURE.md`.*
