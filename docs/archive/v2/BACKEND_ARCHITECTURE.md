# Shades — Backend Architecture & Best Practices

**Runtime:** Node.js (LTS, v20+)
**Framework:** Express.js
**Language:** JavaScript (no TypeScript)
**Module system:** ES Modules (`import` / `export`) — `"type": "module"` in `package.json`
**Database:** MongoDB + Mongoose (with 2dsphere geospatial indexes)
**Cache & Queue Backend:** Redis
**Job Queue:** BullMQ
**Embeddings:** Google Gemini `gemini-embedding-001` via `@google/generative-ai`
**LLM extraction:** Google Gemini (event details from Instagram captions — §21)

> Every contributor and AI agent working on this codebase must follow these conventions.
> Also read: `PRODUCT.md` (product specification), `FRONTEND_ARCHITECTURE.md` (client patterns).
>
> **v2 document.** Shades pivoted from a global identity-free taste globe to a playful live
> map of events in Delhi NCR. Where this doc and v1 disagree, **v2 wins**.
>
> **Events are now the primary domain.** The `events` module, `admin` role, event-type master
> data, public listing, interest/wishlist actions, and the local admin promotion command are
> implemented. Import review, locality curation, and automated ingestion remain future work.
> Sections describing the v1 globe clustering, matching and RSS-import workers are retained
> under **Parked (v1)** headings. They still support the separate personal-shades experience;
> Redis-backed workers are optional for the event API in local development.

---

## 1. Stack Justification

This is not a CRUD app. The core domain involves geospatial aggregation, vector similarity, external API integration, and asynchronous data processing. Stack choices reflect that:

| Concern | Choice | Why |
|---|---|---|
| Runtime | Node.js LTS | Same language as frontend; mature ecosystem; great for I/O-heavy work |
| Framework | Express | Boring, stable, well-understood. No need for fastify-level perf at MVP scale |
| DB | MongoDB + Mongoose | Variable schema per shade type; 2dsphere geospatial indexes; native vector storage; easy to evolve |
| Cache | Redis | Cluster aggregations cache, rate-limit counters, Spotify token cache, BullMQ backend |
| Job Queue | BullMQ | Spotify/Letterboxd/Goodreads parsing + embedding generation must be async. BullMQ is the modern, well-maintained queue for Node + Redis |
| Geospatial Clustering | H3 (`h3-js`) | Uber's hexagonal hierarchical index. Native multi-resolution = perfect for zoom-level clustering |
| Embeddings | Gemini `gemini-embedding-001` | Free tier, generous limits. See `PRODUCT.md` §7 |
| RSS Parsing | `rss-parser` | Letterboxd and Goodreads integration |
| Validation | Joi | Familiar pattern from reference projects |
| Module system | ES Modules (`import`/`export`) | Modern syntax, matches frontend; native Node 20+ support; no transpilation needed |

---

## 2. Folder Structure

```
backend/
├── src/
│   ├── config/
│   │   ├── db.js                       # Mongoose connection
│   │   ├── redis.js                    # ioredis client (shared by BullMQ + cache + rate-limit)
│   │   ├── env.js                      # Centralised env var exports with fail-fast validation
│   │   ├── gemini.js                   # Gemini SDK client singleton
│   │   ├── spotify.js                  # Spotify auth + axios instance
│   │   └── bull.js                     # BullMQ queue + worker defaults
│   │
│   ├── middlewares/
│   │   ├── auth.js                     # JWT verify → attaches req.user
│   │   ├── validate.js                 # Joi schema validation
│   │   ├── rateLimit.js                # Redis-backed per-route rate limiting
│   │   └── errorHandler.js             # Global error handler (last middleware)
│   │
│   ├── modules/                        # Feature-based modules (HTTP layer)
│   │   ├── events/                     # (Phase 3) PRIMARY v2 DOMAIN — see §21
│   │   │   ├── event.routes.js
│   │   │   ├── event.controller.js
│   │   │   └── event.service.js
│   │   ├── admin/                      # (Phase 4) review queue + link import — see §22
│   │   │   ├── admin.routes.js
│   │   │   ├── admin.controller.js
│   │   │   └── admin.service.js
│   │   ├── people/                     # (Phase 5) locality-grouped people — see §23
│   │   │   ├── people.routes.js
│   │   │   ├── people.controller.js
│   │   │   └── people.service.js
│   │   ├── auth/
│   │   │   ├── auth.routes.js
│   │   │   ├── auth.controller.js
│   │   │   └── auth.service.js
│   │   ├── users/
│   │   │   ├── user.routes.js
│   │   │   ├── user.controller.js
│   │   │   └── user.service.js
│   │   ├── shades/
│   │   │   ├── shade.routes.js
│   │   │   ├── shade.controller.js
│   │   │   ├── shade.service.js
│   │   │   └── definitions/            # Shade registry — one file per shade
│   │   │       ├── index.js            # Registry export
│   │   │       ├── music.js
│   │   │       ├── cinema.js
│   │   │       ├── books.js
│   │   │       ├── hobbies.js
│   │   │       └── mood.js
│   │   ├── globe/                      # PARKED (v1) — H3 cluster aggregation, see §11
│   │   │   ├── globe.routes.js
│   │   │   ├── globe.controller.js
│   │   │   └── globe.service.js
│   │   ├── feed/                       # PARKED (v1) — list view
│   │   │   ├── feed.routes.js
│   │   │   ├── feed.controller.js
│   │   │   └── feed.service.js
│   │   ├── matching/                   # PARKED (v1) — AI Match, see §14.1
│   │   │   ├── matching.routes.js
│   │   │   ├── matching.controller.js
│   │   │   └── matching.service.js
│   │   ├── connections/                # Connection requests
│   │   │   ├── connection.routes.js
│   │   │   ├── connection.controller.js
│   │   │   └── connection.service.js
│   │   ├── messaging/                  # 1:1 conversations
│   │   │   ├── messaging.routes.js
│   │   │   ├── messaging.controller.js
│   │   │   └── messaging.service.js
│   │   └── moderation/                 # Block + report
│   │       ├── moderation.routes.js
│   │       ├── moderation.controller.js
│   │       └── moderation.service.js
│   │
│   ├── models/                         # All Mongoose schemas
│   │   ├── User.js
│   │   ├── UserShade.js
│   │   ├── ConnectionRequest.js
│   │   ├── Conversation.js
│   │   ├── Message.js
│   │   ├── BlockList.js
│   │   └── Report.js
│   │
│   ├── services/                       # Cross-cutting services (no HTTP layer)
│   │   ├── embedding/
│   │   │   ├── index.js                # EmbeddingService abstraction
│   │   │   └── providers/
│   │   │       └── gemini.js           # Gemini implementation
│   │   ├── external/                   # External API integrations
│   │   │   ├── spotify.js              # Artist search autocomplete (playlist flow retired §10.1)
│   │   │   ├── letterboxd.js           # RSS parsing
│   │   │   ├── tmdb.js                 # Film genre enrichment (§10.4)
│   │   │   └── goodreads.js            # RSS parsing
│   │   ├── geo/
│   │   │   ├── h3.js                   # H3 cell helpers + zoom mapping
│   │   │   └── geocoding.js            # MapTiler forward + reverse geocoding (§10.5)
│   │   └── moderation/
│   │       └── profanity.js            # Profanity filter wrapper
│   │
│   ├── queues/                         # BullMQ queue definitions (used by HTTP layer to enqueue)
│   │   ├── index.js
│   │   ├── letterboxdFetch.queue.js
│   │   ├── goodreadsFetch.queue.js
│   │   └── embeddingGenerate.queue.js
│   │
│   ├── workers/                        # BullMQ worker process logic
│   │   ├── index.js                    # Worker registry
│   │   ├── letterboxdFetch.worker.js
│   │   ├── goodreadsFetch.worker.js
│   │   └── embeddingGenerate.worker.js  # Music has no worker — manual-fill only (see §10.1)
│   │
│   ├── utils/
│   │   ├── asyncWrapper.js
│   │   ├── ApiError.js
│   │   ├── ApiResponse.js
│   │   ├── cosineSimilarity.js
│   │   ├── jwt.js                      # Token sign + verify helpers
│   │   └── bbox.js                     # Bounding box → H3 cell helpers
│   │
│   ├── validation/                     # Joi schemas
│   │   ├── authSchema.js
│   │   ├── userSchema.js
│   │   ├── shadeSchemas/               # One per shade
│   │   │   ├── musicSchema.js
│   │   │   ├── cinemaSchema.js
│   │   │   ├── booksSchema.js
│   │   │   ├── hobbiesSchema.js
│   │   │   └── moodSchema.js
│   │   ├── connectionSchema.js
│   │   ├── messageSchema.js
│   │   └── commonRules.js
│   │
│   ├── constants/
│   │   ├── shades.js                   # Shade IDs, label limits
│   │   ├── h3Resolutions.js            # Zoom level → H3 resolution mapping
│   │   ├── rateLimits.js               # AI Match quota, etc.
│   │   └── statuses.js                 # All status enums
│   │
│   ├── routes/
│   │   └── index.js                    # Master router — mounts all module routes
│   │
│   └── app.js                          # Express app setup
│
├── server.js                           # HTTP server entry point
├── worker.js                           # BullMQ worker entry point (separate process)
├── .env
├── .env.example
└── package.json
```

**Two entry points.** `server.js` runs the HTTP API. `worker.js` runs background job workers. In production they run as separate services (e.g., two containers). Locally they can run side-by-side via `npm run dev` and `npm run worker:dev` (separate terminals or `concurrently`).

### 2.1 Module convention

Every `.js` file in `backend/` is an ES Module. `package.json` carries `"type": "module"`, so files use `import` / `export` syntax exclusively. Two rules:

- **Relative imports must include the `.js` extension** (e.g. `import x from './foo.js'`, not `from './foo'`). Node's ESM resolver does not auto-append extensions. Omitting it will throw `ERR_MODULE_NOT_FOUND` at runtime.
- **No `require()`, no `module.exports`, no `exports.foo = ...`** anywhere in `backend/`. Mixing is forbidden — the whole tree is pure ESM.

For Node built-ins, prefer the `node:` prefix where useful (`import { register } from 'node:module'`). For CJS-only third-party packages (e.g. `express`, `mongoose`), use a default import: `import express from 'express'` works thanks to Node's CJS↔ESM interop.

---

## 3. Environment Configuration

### `.env`

```
PORT=5000
NODE_ENV=development

MONGO_URI=mongodb://localhost:27017/shades
REDIS_URL=redis://localhost:6379

JWT_SECRET=your_jwt_secret_here
JWT_EXPIRES_IN=7d

GEMINI_API_KEY=your_gemini_key_here

SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret

MAPTILER_API_KEY=your_maptiler_key_here
TMDB_ACCESS_TOKEN=your_tmdb_read_access_token_here

S3_BUCKET=shades-uploads
S3_REGION=ap-south-1
S3_ACCESS_KEY_ID=
S3_SECRET_ACCESS_KEY=

CORS_ORIGIN=http://localhost:5173
```

### `src/config/env.js`

Fails fast on startup if any required var is missing. Single import point for all env throughout the codebase.

```js
const requiredEnvVars = [
  'MONGO_URI', 'REDIS_URL', 'JWT_SECRET',
  'GEMINI_API_KEY', 'SPOTIFY_CLIENT_ID', 'SPOTIFY_CLIENT_SECRET',
  'MAPTILER_API_KEY', 'TMDB_ACCESS_TOKEN',
];

requiredEnvVars.forEach((key) => {
  if (!process.env[key]) {
    throw new Error(`Missing required environment variable: ${key}`);
  }
});

export const port = Number(process.env.PORT) || 5000;
export const nodeEnv = process.env.NODE_ENV || 'development';
export const mongoUri = process.env.MONGO_URI;
export const redisUrl = process.env.REDIS_URL;
export const jwt = {
  secret: process.env.JWT_SECRET,
  expiresIn: process.env.JWT_EXPIRES_IN || '7d',
};
export const gemini = { apiKey: process.env.GEMINI_API_KEY };
export const spotify = {
  clientId: process.env.SPOTIFY_CLIENT_ID,
  clientSecret: process.env.SPOTIFY_CLIENT_SECRET,
};
export const maptiler = { apiKey: process.env.MAPTILER_API_KEY };
export const tmdb = { accessToken: process.env.TMDB_ACCESS_TOKEN };
export const s3 = {
  bucket: process.env.S3_BUCKET,
  region: process.env.S3_REGION,
  accessKeyId: process.env.S3_ACCESS_KEY_ID,
  secretAccessKey: process.env.S3_SECRET_ACCESS_KEY,
};
export const corsOrigin = process.env.CORS_ORIGIN || 'http://localhost:5173';
```

---

## 4. Core Utilities

### 4.1 `asyncWrapper.js`

```js
const asyncWrapper = (fn) => (req, res, next) =>
  Promise.resolve(fn(req, res, next)).catch(next);

export default asyncWrapper;
```

### 4.2 `ApiError.js`

```js
class ApiError extends Error {
  constructor(statusCode, message, errors = []) {
    super(message);
    this.statusCode = statusCode;
    this.errors = errors;
    this.isOperational = true;
  }
}

export default ApiError;
```

### 4.3 `ApiResponse.js`

```js
class ApiResponse {
  constructor(statusCode, data, message = 'Success') {
    this.statusCode = statusCode;
    this.data = data;
    this.message = message;
    this.success = statusCode < 400;
  }
}

export default ApiResponse;
```

### 4.4 `cosineSimilarity.js`

Used by the matching service.

```js
const cosineSimilarity = (a, b) => {
  if (a.length !== b.length) throw new Error('Vector dimension mismatch');
  let dot = 0, magA = 0, magB = 0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    magA += a[i] * a[i];
    magB += b[i] * b[i];
  }
  return dot / (Math.sqrt(magA) * Math.sqrt(magB));
};

export default cosineSimilarity;
```

### 4.5 `jwt.js`

```js
import jsonwebtoken from 'jsonwebtoken';
import { jwt as jwtConfig } from '../config/env.js';

export const signToken = (payload) =>
  jsonwebtoken.sign(payload, jwtConfig.secret, { expiresIn: jwtConfig.expiresIn });

export const verifyToken = (token) => jsonwebtoken.verify(token, jwtConfig.secret);
```

---

## 5. Middleware

### 5.1 `auth.js`

```js
import ApiError from '../utils/ApiError.js';
import asyncWrapper from '../utils/asyncWrapper.js';
import { verifyToken } from '../utils/jwt.js';
import User from '../models/User.js';

const authenticate = asyncWrapper(async (req, res, next) => {
  const token = req.headers.authorization?.split(' ')[1];
  if (!token) throw new ApiError(401, 'No token provided');

  const decoded = verifyToken(token);
  const user = await User.findById(decoded.id).select('-passwordHash');
  if (!user || !user.isActive) throw new ApiError(401, 'Unauthorised');

  req.user = user;
  next();
});

export default authenticate;
```

### 5.2 `validate.js`

```js
import ApiError from '../utils/ApiError.js';

const validate = (schema, target = 'body') => (req, res, next) => {
  const { error, value } = schema.validate(req[target], {
    abortEarly: false,
    stripUnknown: true,
  });
  if (error) {
    throw new ApiError(400, 'Validation failed', error.details.map((d) => d.message));
  }
  req[target] = value;
  next();
};

export default validate;
```

### 5.3 `rateLimit.js`

Redis-backed sliding window. Used for AI Match (5/shade/7d) and general API spam protection.

```js
import redis from '../config/redis.js';
import ApiError from '../utils/ApiError.js';

const rateLimit = ({ keyFn, limit, windowSec }) => async (req, res, next) => {
  const key = keyFn(req);
  const now = Date.now();
  const windowStart = now - windowSec * 1000;

  await redis.zremrangebyscore(key, 0, windowStart);
  const count = await redis.zcard(key);

  if (count >= limit) {
    throw new ApiError(429, 'Rate limit exceeded');
  }

  await redis.zadd(key, now, `${now}-${Math.random()}`);
  await redis.expire(key, windowSec);
  next();
};

export default rateLimit;
```

### 5.4 `errorHandler.js`

```js
import { nodeEnv } from '../config/env.js';

const errorHandler = (err, req, res, next) => {
  const statusCode = err.statusCode || 500;
  const message = err.isOperational ? err.message : 'Internal Server Error';

  res.status(statusCode).json({
    success: false,
    statusCode,
    message,
    errors: err.errors || [],
    ...(nodeEnv === 'development' && { stack: err.stack }),
  });
};

export default errorHandler;
```

---

## 6. Data Models

### 6.1 `User.js`

```js
const userSchema = new mongoose.Schema({
  email: { type: String, required: true, unique: true, lowercase: true, trim: true, index: true },
  username: { type: String, required: true, unique: true, trim: true, index: true,
              match: /^[a-zA-Z0-9_]{3,20}$/ },
  passwordHash: { type: String, required: true },

  // Coordinates are the source of truth — the user explicitly chose this
  // point on the LocationPicker (March 2026 overhaul). No granularity enum
  // anymore: precision is whatever pin the user dropped.
  location: {                                  // GeoJSON Point
    type: { type: String, enum: ['Point'], default: 'Point' },
    coordinates: { type: [Number], required: true },   // [lng, lat]
  },
  locationPlaceName: { type: String, required: true, maxLength: 300 },  // "Bandra West, Mumbai, Maharashtra, India"

  h3Cells: {                                            // Pre-computed per resolution for cluster queries
    res1: String, res2: String, res3: String,
    res4: String, res5: String, res6: String,
    res7: String, res8: String, res9: String,
  },

  avatar: { url: String, key: String },                // S3 reference, optional

  // Handles, not URLs. Frontend builds the URL via utils/socialUrls.js.
  // A leading `@` is stripped server-side (utils/socialHandle.js) before
  // Mongoose validators check the per-platform regex.
  socialHandles: {
    instagram: String,  // [a-zA-Z0-9_.-]{1,30}
    twitter:   String,  // same
    discord:   String,  // [a-z0-9_.]{2,32} — Discord's 2023 handle format
    linkedin:  String,  // [a-zA-Z0-9-]{3,100} (the slug from /in/<slug>)
    snapchat:  String,
    github:    String,
    website:   String,  // full URL — websites have no handle form
  },

  unlockedShades: { type: [String], default: [] },     // ['music', 'cinema', ...]

  isActive: { type: Boolean, default: true },
  lastSeenAt: Date,
}, { timestamps: true });

userSchema.index({ location: '2dsphere' });
```

**Notes:**
- `h3Cells` are denormalised on the User. When location updates, recompute all resolutions.
- Coordinates + `locationPlaceName` are returned to ALL viewers (post-overhaul). Privacy is the user's choice of pin precision, not a server-side flag — see PRODUCT.md §8.4.
- `socialHandles` are stripped from API responses unless requester is the user or a connection.

### 6.2 `UserShade.js`

```js
const userShadeSchema = new mongoose.Schema({
  userId: { type: ObjectId, ref: 'User', required: true, index: true },
  shade: { type: String, enum: ['music', 'cinema', 'books', 'hobbies', 'mood'], required: true },

  data: { type: mongoose.Schema.Types.Mixed, required: true },  // shape per shade definition

  externalSource: {
    type: { type: String, enum: ['spotify-playlist', 'letterboxd', 'goodreads'] },
    url: String,
    lastFetchedAt: Date,
  },

  embedding: { type: [Number], default: null },        // 768 dims when ready
  labelPool: { type: [String], default: [] },          // Pre-extracted display labels for globe rotation

  analysisStatus: {
    type: String,
    enum: ['ready', 'pending', 'analyzing', 'failed'],
    default: 'ready',                                   // 'ready' for manual fill, others for external link flow
  },
  analysisError: String,
}, { timestamps: true });

userShadeSchema.index({ userId: 1, shade: 1 }, { unique: true });
userShadeSchema.index({ shade: 1, analysisStatus: 1 });
```

**Notes:**
- One UserShade per user per shade. Unique compound index enforces this.
- `data` is `Mixed` — its shape is validated at the application layer by the shade definition (see §8).
- `embedding` is null until the embedding job completes.

### 6.3 `ConnectionRequest.js`

```js
const connectionRequestSchema = new mongoose.Schema({
  fromUserId: { type: ObjectId, ref: 'User', required: true, index: true },
  toUserId: { type: ObjectId, ref: 'User', required: true, index: true },
  note: { type: String, maxLength: 280 },
  status: { type: String, enum: ['pending', 'accepted', 'declined'], default: 'pending' },
  respondedAt: Date,
}, { timestamps: true });

connectionRequestSchema.index({ fromUserId: 1, toUserId: 1 }, { unique: true });
```

### 6.4 `Conversation.js` & `Message.js`

```js
// Conversation
const conversationSchema = new mongoose.Schema({
  participants: { type: [ObjectId], ref: 'User', required: true, validate: (v) => v.length === 2 },
  lastMessageAt: Date,
}, { timestamps: true });
conversationSchema.index({ participants: 1 });

// Message
const messageSchema = new mongoose.Schema({
  conversationId: { type: ObjectId, ref: 'Conversation', required: true, index: true },
  senderId: { type: ObjectId, ref: 'User', required: true },
  body: { type: String, required: true, maxLength: 500 },
}, { timestamps: true });
messageSchema.index({ conversationId: 1, createdAt: -1 });
```

### 6.5 `BlockList.js`, `Report.js`

```js
const blockListSchema = new mongoose.Schema({
  blockerId: { type: ObjectId, ref: 'User', required: true, index: true },
  blockedId: { type: ObjectId, ref: 'User', required: true, index: true },
}, { timestamps: true });
blockListSchema.index({ blockerId: 1, blockedId: 1 }, { unique: true });

const reportSchema = new mongoose.Schema({
  reporterId: { type: ObjectId, ref: 'User', required: true },
  targetType: { type: String, enum: ['user', 'message'], required: true },
  targetId: { type: ObjectId, required: true },
  reason: { type: String, required: true },
  status: { type: String, enum: ['pending', 'reviewed', 'actioned'], default: 'pending' },
}, { timestamps: true });
```

**AI Match usage is NOT stored in MongoDB.** It lives in Redis as a sorted set per user-shade with timestamp scores, naturally expiring via the rate-limit middleware logic (§5.3). See §14.

---

## 7. Module Pattern (Controller / Service Split)

Identical to the reference project's pattern.

- **Routes** — HTTP method + path + middleware chain. Zero logic.
- **Controllers** — receive `req`, call service, send `res` via `ApiResponse`. No DB queries.
- **Services** — all business logic + DB interactions. Throw `ApiError` for known failures.

### Example: Shade Module

**`shade.routes.js`**
```js
import { Router } from 'express';
import authenticate from '../../middlewares/auth.js';
import validate from '../../middlewares/validate.js';
import * as ctrl from './shade.controller.js';
import { fillShadeSchema, fillFromLinkSchema } from '../../validation/shadeSchemas/index.js';

const router = Router();

router.get('/',                authenticate, ctrl.listDefinitions);
router.get('/me',              authenticate, ctrl.getMyShades);
router.post('/:shadeId/fill',  authenticate, validate(fillShadeSchema), ctrl.fillShade);
router.post('/:shadeId/fill-from-link', authenticate, validate(fillFromLinkSchema), ctrl.fillFromLink);
router.get('/:shadeId/analysis-status', authenticate, ctrl.getAnalysisStatus);
router.patch('/:shadeId',      authenticate, validate(fillShadeSchema), ctrl.updateShade);
router.delete('/:shadeId',     authenticate, ctrl.deleteShade);

export default router;
```

**`shade.controller.js`**
```js
import asyncWrapper from '../../utils/asyncWrapper.js';
import ApiResponse from '../../utils/ApiResponse.js';
import * as ShadeService from './shade.service.js';

export const fillShade = asyncWrapper(async (req, res) => {
  const shade = await ShadeService.fillShade(req.user._id, req.params.shadeId, req.body);
  res.status(201).json(new ApiResponse(201, shade, 'Shade unlocked'));
});

export const fillFromLink = asyncWrapper(async (req, res) => {
  const job = await ShadeService.fillFromLink(req.user._id, req.params.shadeId, req.body.url);
  res.status(202).json(new ApiResponse(202, job, 'Analysis queued'));
});
```

**`shade.service.js`**
```js
import UserShade from '../../models/UserShade.js';
import User from '../../models/User.js';
import ApiError from '../../utils/ApiError.js';
import shadeDefinitions from './definitions/index.js';
// No spotify-analysis queue — Music is manual-fill only (see §10.1).
import {
  letterboxdFetchQueue,
  goodreadsFetchQueue,
} from '../../queues/index.js';
import embeddingService from '../../services/embedding/index.js';

export const fillShade = async (userId, shadeId, data) => {
  const definition = shadeDefinitions[shadeId];
  if (!definition) throw new ApiError(400, 'Unknown shade');

  const labelPool = definition.buildLabelPool(data);
  const embeddingText = definition.buildEmbeddingText(data);
  const embedding = await embeddingService.embed(embeddingText);

  const shade = await UserShade.findOneAndUpdate(
    { userId, shade: shadeId },
    { data, labelPool, embedding, analysisStatus: 'ready' },
    { new: true, upsert: true }
  );

  await User.updateOne({ _id: userId }, { $addToSet: { unlockedShades: shadeId } });

  return shade;
};

export const fillFromLink = async (userId, shadeId, url) => {
  const definition = shadeDefinitions[shadeId];
  if (!definition?.hasExternalLink) throw new ApiError(400, 'Shade does not support external links');

  const shade = await UserShade.findOneAndUpdate(
    { userId, shade: shadeId },
    { externalSource: { type: definition.externalLinkType, url }, analysisStatus: 'pending' },
    { new: true, upsert: true }
  );

  // Route to correct queue. Music has no entry — it's manual-fill only.
  const queueMap = {
    'letterboxd': letterboxdFetchQueue,
    'goodreads': goodreadsFetchQueue,
  };
  await queueMap[definition.externalLinkType].add('analyze', { userShadeId: shade._id, url });

  return { jobId: shade._id, status: 'pending' };
};
```

---

## 8. The Shade System (Registry Pattern)

> **v2 note.** The registry pattern below is correct and stays. What changes is the *contents*:
> v2 defines **eight** shades (`music`, `comedy`, `film_art`, `books`, `food`, `move`, `tech`,
> `walks`) used for both events and people, replacing the v1 five. Cinema merges into
> Film & Art; Hobbies & Travel and Mood are retired. Phase 5 reconciles
> `modules/shades/definitions/` and `constants/shades.js` with the new catalog, and adds the
> new per-shade forms from `PRODUCT.md` §5. `aiMatchEnabled` becomes vestigial (§14).
>
> Adding a ninth shade must stay a data change, not a rewrite.

Shades are not hardcoded across the codebase. Each shade is a self-contained definition exposing:

- `id` — short name (`'music'`)
- `name` — display label (`'Music'`)
- `schema` — Joi schema for the `data` payload
- `hasExternalLink` — boolean. **Music is `false`** — its prior Spotify-playlist flow was retired (see §10.1). Cinema and Books are still `true`.
- `externalLinkType` — `'letterboxd' | 'goodreads'`. (The `'spotify-playlist'` value still exists in `constants/statuses.js` as an enum entry so existing `UserShade.externalSource` documents validate, but no new shade definition should set it.)
- `buildEmbeddingText(data)` — returns the string to embed
- `buildLabelPool(data)` — returns array of strings for globe rotation
- `aiMatchEnabled` — boolean (false for Hobbies, Mood)

### `modules/shades/definitions/music.js`

```js
import Joi from 'joi';

export default {
  id: 'music',
  name: 'Music',
  // Manual fill only — Spotify retired access to /v1/playlists/* for new
  // Client Credentials apps (Nov 2024 / Feb 2026). The fill form uses
  // Spotify's still-working search endpoint for artist autocomplete via
  // GET /shades/music/search-artists (see §10.1).
  hasExternalLink: false,
  aiMatchEnabled: true,

  schema: Joi.object({
    artists: Joi.array().items(Joi.string().max(100)).min(1).required(),
    songs: Joi.array().items(Joi.string().max(150)).max(20).optional(),
    genres: Joi.array().items(Joi.string().max(50)).min(1).required(),
    moodDescription: Joi.string().max(200).allow('').optional(),
  }),

  buildEmbeddingText(data) {
    return [
      ...(data.artists || []),
      ...(data.genres || []),
      data.moodDescription || '',
    ].filter(Boolean).join(' • ');
  },

  buildLabelPool(data) {
    return (data.artists || []).slice(0, 10);
  },
};
```

### `modules/shades/definitions/index.js`

```js
import music from './music.js';
import cinema from './cinema.js';
import books from './books.js';
import hobbies from './hobbies.js';
import mood from './mood.js';

export default { music, cinema, books, hobbies, mood };
```

**Adding a 6th shade in v2** is a single new file in `definitions/` plus the enum addition on `UserShade`. No other code touches it.

---

## 9. EmbeddingService Abstraction

Per `PRODUCT.md` §7, Gemini is the only provider. The abstraction exists so it can be swapped later without touching call sites.

### `services/embedding/index.js`

```js
import GeminiProvider from './providers/gemini.js';

class EmbeddingService {
  constructor(provider) { this.provider = provider; }
  async embed(text) { return this.provider.embed(text); }
  async embedBatch(texts) { return this.provider.embedBatch(texts); }
}

export default new EmbeddingService(new GeminiProvider());
```

### `services/embedding/providers/gemini.js`

```js
import { GoogleGenerativeAI } from '@google/generative-ai';
import { gemini } from '../../../config/env.js';

class GeminiProvider {
  constructor() {
    this.client = new GoogleGenerativeAI(gemini.apiKey);
    this.model = this.client.getGenerativeModel({ model: 'gemini-embedding-001' });
  }

  async embed(text) {
    const result = await this.model.embedContent(text);
    return result.embedding.values;       // 768-dim array
  }

  async embedBatch(texts) {
    return Promise.all(texts.map((t) => this.embed(t)));
  }
}

export default GeminiProvider;
```

**Rule:** Never call the Gemini SDK directly from a controller, service, or worker. Always go through `services/embedding`.

---

## 10. External Integrations

### 10.1 Spotify (`services/external/spotify.js`)

**Auth:** Client Credentials flow. Access token cached in Redis (TTL 50min — token lives 60min, refresh early). On a 401 from a resource call we drop the cached token and retry once with a fresh one (handles credential rotation + cross-app cache contamination).

**Endpoints used:**
- `POST /api/token` — mint a Client Credentials token
- `GET  /v1/search?type=artist&q=...` — artist autocomplete for the Music fill form (`shadeService.searchArtists`)
- `GET  /v1/artists?ids=...` — bulk artist metadata (name + genres)

**Restricted endpoints (do NOT use — they return 403 for Client Credentials apps as of Nov 2024 / Feb 2026 policy changes):**
- `/v1/playlists/{id}` and `/v1/playlists/{id}/items|tracks` — used to power the Music playlist-URL flow; that flow has been retired (PRODUCT.md §5.1)
- `/v1/audio-features/*`
- `/v1/recommendations`
- `/v1/audio-analysis/*`

```js
import axios from 'axios';
import redis from '../../config/redis.js';
import { spotify } from '../../config/env.js';

const TOKEN_KEY = 'spotify:access_token';

const getAccessToken = async () => {
  const cached = await redis.get(TOKEN_KEY);
  if (cached) return cached;

  const credentials = Buffer.from(`${spotify.clientId}:${spotify.clientSecret}`).toString('base64');
  const { data } = await axios.post(
    'https://accounts.spotify.com/api/token',
    'grant_type=client_credentials',
    {
      headers: {
        Authorization: `Basic ${credentials}`,
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    }
  );

  await redis.set(TOKEN_KEY, data.access_token, 'EX', 50 * 60);
  return data.access_token;
};

const apiCall = async (url) => {
  const token = await getAccessToken();
  try {
    return await axios.get(url, { headers: { Authorization: `Bearer ${token}` } });
  } catch (err) {
    if (err?.response?.status === 401) {
      // Cached token is stale — drop it, mint a fresh one, retry once.
      await redis.del(TOKEN_KEY);
      const fresh = await getAccessToken();
      return axios.get(url, { headers: { Authorization: `Bearer ${fresh}` } });
    }
    throw err;
  }
};

export const fetchArtists = async (artistIds) => {
  // Batch by 50 (Spotify's max)
  const batches = [];
  for (let i = 0; i < artistIds.length; i += 50) batches.push(artistIds.slice(i, i + 50));
  const results = await Promise.all(batches.map(async (batch) => {
    const { data } = await apiCall(`https://api.spotify.com/v1/artists?ids=${batch.join(',')}`);
    return data.artists;
  }));
  return results.flat();
};

export const searchArtists = async (q) => {
  const { data } = await apiCall(`https://api.spotify.com/v1/search?type=artist&q=${encodeURIComponent(q)}&limit=10`);
  return data.artists.items;
};
```

**Artist search caching.** `shadeService.searchArtists` (called by `GET /shades/music/search-artists`) wraps the raw `searchArtists` and caches the stripped `{ id, name, genres, image }` array in Redis under `spotify:artist-search:<lowercased q>` for 1 hour. The endpoint is rate-limited at 30 req/min per user via the `rateLimit` middleware.

### 10.2 Letterboxd (`services/external/letterboxd.js`) — **Parked (v1)**

> Retired from active use in v2. The Cinema shade merged into Film & Art, and v2 has no
> RSS-import path. Code remains; do not build on it.

No official API. Use public RSS via `rss-parser`. The frontend submits a bare **username** (not a URL) — the worker constructs the feed URL.

```js
import Parser from 'rss-parser';

const parser = new Parser({
  customFields: {
    item: [['letterboxd:filmYear', 'filmYear'], ['letterboxd:memberRating', 'rating']],
  },
});

export const fetchUserDiary = async (username) => {
  const feed = await parser.parseURL(`https://letterboxd.com/${username}/rss/`);
  return feed.items.map((item) => ({
    title: item.title?.replace(/, \d{4} - .*$/, '').trim(),  // strip ", YYYY - ★★★★"
    year: item.filmYear,
    rating: parseFloat(item.rating) || null,
    watchedAt: item.pubDate,
  }));
};

// 4★+ entries are favorites. Returns the rich { title, year } shape so the
// downstream TMDb enrichment can disambiguate remakes by year.
export const extractFavorites = (diary) =>
  diary.filter((d) => d.rating !== null && d.rating >= 4 && d.title)
       .map((d) => ({ title: d.title, year: d.year || null }));
```

**Caching:** 24h per username in Redis with key `letterboxd:diary:${username}`. Don't re-fetch on every edit-preview.

**Genre enrichment.** Letterboxd RSS does not expose film genre. The Letterboxd worker calls `tmdb.enrichFilmsWithGenres(favorites)` after the RSS fetch — see §10.4. If TMDb is misconfigured or rate-limited, the worker degrades gracefully (empty genres array, user picks them on the review step).

### 10.3 Goodreads (`services/external/goodreads.js`) — **Parked (v1)**

> Retired from active use in v2, same reasoning as Letterboxd.

Same RSS pattern. Marked beta per `PRODUCT.md`. Graceful fallback: workers must catch parse errors and mark the UserShade as `failed` with a friendly `analysisError` message; the UI tells the user to fill manually.

### 10.4 TMDb (`services/external/tmdb.js`) — **Parked (v1)**

> Existed only to add genres to films pulled from Letterboxd. With that import path parked,
> TMDb has no caller in v2.

Free for non-commercial use, ~40 req/sec per IP. Used exclusively for film genre enrichment after the Letterboxd fetch — without it, the Cinema shade would end up with an empty genre set.

- **Auth:** `Authorization: Bearer ${TMDB_ACCESS_TOKEN}` (the "Read Access Token" from themoviedb.org/settings/api)
- **Endpoints used:**
  - `GET /search/movie?query={title}&year={year}` — one call per film favorite
  - `GET /genre/movie/list` — one-shot to load the id → name map
- **Caching:** genre map 30d (key `tmdb:genre-map`); per-film hits 30d, per-film misses 1d (so typos eventually re-resolve when TMDb gains the title). Per-film cache key: `tmdb:film:${title.lower}[:${year}]`.
- **Bulk path:** `enrichFilmsWithGenres([{ title, year }, …])` does parallel lookups, unions all genres into a single array, and returns `{ enriched, genres }`. Individual film errors do NOT throw — they fall back to `{ found: false }` so the worker can keep going.

### 10.5 MapTiler (`services/geo/geocoding.js`)

Geocoding provider for the LocationPicker. Free tier is 100K geocoding requests/month + 100K map loads/month, no credit card required. Sign up at maptiler.com.

- **Endpoints used:**
  - `GET https://api.maptiler.com/geocoding/{query}.json?key=…&limit=5&proximity=lng,lat` — forward search
  - `GET https://api.maptiler.com/geocoding/{lng},{lat}.json?key=…` — reverse
- **Caching:**
  - Forward: `maptiler:search:${q.lower}:l${limit}[:p${lng,lat}]` for 24h
  - Reverse: `maptiler:reverse:${lng:.3f}:${lat:.3f}` for 30 days. The 3-decimal precision (~100m) is a deliberate match for the cache: tiny nudges of the pin hit the same entry.
- **Error mapping:** 401/403 → `MapTiler key misconfigured`; 429 → `MapTiler rate limit hit`; everything else propagates.
- **Frontend access:** the browser does NOT hit MapTiler's geocoding API directly — requests proxy through `/api/v1/geo/search` and `/api/v1/geo/reverse` so we keep the key server-side, rate-limit, and cache. These two routes are **public (no `authenticate`)** because the LocationPicker runs during registration before a JWT exists; the rate limit is therefore keyed **per IP** (60 req/min via the `rateLimit` middleware) — see §13. Map tiles, however, ARE loaded directly from MapTiler with the public key (restrict by HTTP referrer in production).

---

## 11. Geospatial & Clustering — **Parked (v1)**

> **Parked.** The H3 multi-resolution clustering below powers `GET /globe`, which served the
> v1 identity-free taste globe. In v2, **events** are clustered client-side by Mapbox
> (`cluster: true` on the GeoJSON source), and **people** are grouped per locality, not per
> H3 cell (§23). The code still works and the endpoint still responds; it is simply no longer
> the path the product takes.
>
> Two things here remain live and are *not* parked:
> - `services/geo/geocoding.js` (MapTiler) — still used, and Phase 4 adds venue geocoding on
>   top of it. See §11.5.
> - The `2dsphere` index on `User.location`.
>
> If the globe endpoint is ever revived, note the performance findings recorded in
> `docs/archive/PROJECT_STATE_v1.md` §6.1: the aggregation filters on `h3Cells.resN` *after*
> a `$lookup`, so no index can serve it, and no index on `h3Cells.*` exists.

### 11.1 H3 Resolution Mapping (`constants/h3Resolutions.js`)

H3 is Uber's hexagonal hierarchical spatial index. Each "resolution" level subdivides the previous. Resolution 0 has ~120 cells globally; resolution 15 has trillions.

```js
// Zoom level (from frontend) → H3 resolution
export const ZOOM_TO_H3 = {
  0: 1,   // Globe view — ~840 cells worldwide
  1: 3,   // Continent — ~41K cells
  2: 4,   // Large country
  3: 5,   // Country / state
  4: 7,   // City
  5: 9,   // Locality (max zoom)
};

export const ALL_RESOLUTIONS = [1, 3, 4, 5, 7, 9];
```

### 11.2 H3 Helpers (`services/geo/h3.js`)

```js
import { latLngToCell, cellToLatLng, polygonToCells } from 'h3-js';
import { ALL_RESOLUTIONS } from '../../constants/h3Resolutions.js';

export const computeAllCells = (lat, lng) => {
  const cells = {};
  ALL_RESOLUTIONS.forEach((res) => {
    cells[`res${res}`] = latLngToCell(lat, lng, res);
  });
  return cells;
};

export const cellsInBoundingBox = (bbox, resolution) => {
  // bbox: [minLng, minLat, maxLng, maxLat]
  const polygon = [[
    [bbox[1], bbox[0]],
    [bbox[1], bbox[2]],
    [bbox[3], bbox[2]],
    [bbox[3], bbox[0]],
    [bbox[1], bbox[0]],
  ]];
  return polygonToCells(polygon, resolution);
};

export const cellCentroid = (cellId) => {
  const [lat, lng] = cellToLatLng(cellId);
  return { lat, lng };
};
```

### 11.3 Cluster Aggregation Strategy

**Clusters are computed on demand, cached in Redis.** No separate cluster collection.

Flow for `GET /globe?shade=music&zoom=3&bbox=...`:

1. Map `zoom` to H3 resolution via `ZOOM_TO_H3`.
2. Compute cells in bbox via `cellsInBoundingBox(bbox, resolution)`.
3. Cache key: `clusters:${shade}:${resolution}:${bboxHash}`.
4. If cached (TTL 5min), return.
5. Otherwise: MongoDB aggregation.

**Aggregation pipeline** (in `globe.service.js`):

```js
export const aggregateClusters = async ({ shade, resolution, cellIds }) => {
  const cellKey = `h3Cells.res${resolution}`;
  // res7 (city) / res9 (locality). Only here do we let a singleton cluster
  // carry a tappable userId — see the privacy gate below.
  const isDeepResolution = resolution >= 7;

  const groups = await UserShade.aggregate([
    { $match: { shade, embedding: { $ne: null } } },
    { $lookup: { from: 'users', localField: 'userId', foreignField: '_id', as: 'user' } },
    { $unwind: '$user' },
    { $match: { [`user.${cellKey}`]: { $in: cellIds }, 'user.isActive': true } },
    {
      $group: {
        _id: `$user.${cellKey}`,
        count: { $sum: 1 },
        labels: { $push: { $arrayElemAt: ['$labelPool', 0] } },
        firstUserId: { $first: '$userId' },   // kept server-side; surfaced only below
      },
    },
    { $project: { count: 1, labels: { $slice: ['$labels', 20] }, firstUserId: 1 } },
  ]);

  return groups.map((g) => {
    const cluster = { id: g._id, centroid: cellCentroid(g._id), count: g.count, labels: g.labels };
    // Privacy gate: a tappable userId is attached ONLY for a single-user cluster
    // at deep zoom. Multi-user clusters never carry ids, preserving the
    // cluster-level abstraction (PRODUCT §2.3, §8.4).
    if (isDeepResolution && g.count === 1 && g.firstUserId) {
      cluster.userId = g.firstUserId.toString();
    }
    return cluster;
  });
};
```

For each cluster, the frontend gets a centroid (computed via `cellCentroid`), count, and up to 20 sample labels to shuffle through. **At deep zoom (res7/res9) a single-user cluster also carries a `userId`** so the frontend's deep-zoom marker can open that person's profile on tap. This is the *only* place the globe exposes a user id, and only when the cluster is exactly one person — multi-user clusters stay anonymous, so the globe never reveals who is in a group (see FRONTEND §7.4b). The block-list `$match` upstream still applies, so a blocked user is never the surfaced id.

### 11.4 Cache Invalidation

Cache is invalidated under three triggers:

- **User location update** → invalidate all `clusters:*` keys touching the old + new H3 cells (use pattern: `clusters:*:${cellId}`)
- **UserShade create/update** → invalidate `clusters:${shade}:*:${cellIds}` for the affected user's cells
- **UserShade delete** → same as above

Practical implementation: maintain a Redis set per cell + shade combination, listing the cluster cache keys that depend on it. On change, fetch the dependent keys and `DEL` them. If this gets gnarly, fall back to short TTL (60s) and accept eventual consistency.

### 11.5 Geocoding (`services/geo/geocoding.js`)

Geocoding is now powered by MapTiler — see §10.5 for the full integration spec. The two exported functions are:

```js
export const searchPlaces = async (query, { limit = 5, proximity } = {}) => { /* … */ };
//  → [{ id, placeName, coordinates: { lng, lat }, context: { country, region, place, neighborhood } }, …]

export const reverseGeocode = async (lng, lat) => { /* … */ };
//  → { placeName, coordinates: { lng, lat }, context } | null
```

Both call paths cache in Redis (forward 24h, reverse 30d at ~100m precision). Both are wrapped by a module-status error mapper: 401/403 → `MapTiler key misconfigured`, 429 → `MapTiler rate limit hit`.

`auth.service.register` and `user.service.updateLocation` use `reverseGeocode` only as a server-side fallback — the frontend's LocationPicker already calls `/api/v1/geo/reverse` on each pin drop and POSTs the resolved name with the registration. The fallback covers the rare race where the request beats the reverse lookup.

### 11.6 Safety: H3 bbox-resolution guards

H3's `polygonToCells` runs in WASM with a hard memory ceiling. A bbox that's small relative to its resolution emits ~hundreds of cells; an oversized one can demand trillions and crash the WASM runtime (`Memory allocation failed (code: 13)`). The frontend SHOULD only ever request coherent (zoom, bbox) pairs — the bbox shrinks as zoom rises — but the backend treats that as a soft contract and guards against any oversize input.

**The contract:**

1. `cellsInBoundingBox(bbox, resolution)` **never throws**. On any of these conditions it returns `[]` and logs a `console.warn`:
   - Malformed bbox (not 4 finite numbers, min ≥ max)
   - Unknown resolution
   - Estimated cell count exceeds **20 000** (see `MAX_CELLS`)
   - The underlying `polygonToCells` call throws

2. Estimation uses an approximate cell-area table:

   ```js
   const H3_CELL_AREA_DEG2 = {
     1: 32.0,
     3: 0.8,
     4: 0.12,
     5: 0.018,
     7: 0.00038,
     9: 0.0000077,
   };
   ```

   `estimatedCells = bboxAreaDeg² / H3_CELL_AREA_DEG2[resolution]`

3. `globe.controller.js` validates inputs BEFORE the service runs:
   - `zoom` must be an integer in 0..5 — otherwise `400 Invalid zoom`.
   - `bbox` query param must be `minLng,minLat,maxLng,maxLat`, all finite, in-range, with min strictly less than max — otherwise `400 Invalid bbox`.

4. `globe.service.js` re-validates the parsed inputs (defence in depth — the service is also reachable from non-HTTP callers in tests and future internal paths). If `cellsInBoundingBox` returns `[]`, the service short-circuits and returns `[]` without hitting Mongo — a logged debug line records the empty-cell-set decision.

**Invariant for the frontend (see FRONTEND §7.5):** the bbox span SHOULD scale with altitude (`≈ altitude × 60°`). At zoom 5, span < ~2° per side. Sending zoom=5 with a continental bbox is treated as an empty viewport server-side.

---

## 12. Background Jobs (BullMQ)

**Queue status in v2:**

| Queue | Status |
|---|---|
| `embedding-generate` | **Live.** Still generates embeddings on shade create/update |
| `letterboxd-fetch` | **Parked (v1).** No v2 caller — the Cinema RSS path is retired |
| `goodreads-fetch` | **Parked (v1).** No v2 caller |

The BullMQ setup, worker conventions, retry policy and two-process model below are all still
current and apply to any new queue. Phase 6 adds an Instagram-bot queue on the same pattern.

### 12.1 Setup (`config/bull.js`)

```js
import { Queue, Worker } from 'bullmq';
import redis from './redis.js';

const defaultJobOptions = {
  attempts: 3,
  backoff: { type: 'exponential', delay: 5000 },
  removeOnComplete: { count: 100 },
  removeOnFail: { count: 500 },
};

export const makeQueue = (name) => new Queue(name, { connection: redis, defaultJobOptions });
export const makeWorker = (name, processor) => new Worker(name, processor, { connection: redis });
```

### 12.2 Queue Definitions

Each queue is a thin wrapper.

```js
// queues/letterboxdFetch.queue.js
import { makeQueue } from '../config/bull.js';
export default makeQueue('letterboxd-fetch');

// queues/index.js
export { default as letterboxdFetchQueue } from './letterboxdFetch.queue.js';
export { default as goodreadsFetchQueue } from './goodreadsFetch.queue.js';
export { default as embeddingGenerateQueue } from './embeddingGenerate.queue.js';
```

> **Music has no queue.** The Music shade was previously backed by a `spotify-analysis` queue that resolved playlist URLs → tracks → artists → genres. Spotify's Nov 2024 / Feb 2026 policy changes blocked `/v1/playlists/*` for new Client Credentials apps, so the playlist-URL flow and its queue were both removed. Music is now manual-fill only (with Spotify-powered artist autocomplete via `/shades/music/search-artists` — a synchronous request, not a job).

### 12.3 Worker Logic

Workers live in their own process (`worker.js`). The Letterboxd and Goodreads workers follow the same shape — fetch → parse → write data → enqueue an embedding job.

```js
// workers/embeddingGenerate.worker.js
import { makeWorker } from '../config/bull.js';
import UserShade from '../models/UserShade.js';
import shadeDefinitions from '../modules/shades/definitions/index.js';
import embeddingService from '../services/embedding/index.js';

makeWorker('embedding-generate', async (job) => {
  const { userShadeId } = job.data;
  const shade = await UserShade.findById(userShadeId);
  if (!shade) throw new Error('UserShade not found');

  const definition = shadeDefinitions[shade.shade];
  const text = definition.buildEmbeddingText(shade.data);
  const embedding = await embeddingService.embed(text);

  await UserShade.updateOne({ _id: userShadeId }, { embedding });
});
```

### 12.4 Worker Entry Point (`worker.js`)

```js
import 'dotenv/config';
import connectDB from './src/config/db.js';
import redis from './src/config/redis.js';

console.log('Workers initializing...');
await connectDB();
console.log('DB connected');
await redis.ping();
console.log('Redis connected');

await import('./src/workers/index.js');             // side-effect import registers all workers
console.log('Workers registered: letterboxd-fetch, goodreads-fetch, embedding-generate');

if (!process.env.SPOTIFY_CLIENT_ID || !process.env.SPOTIFY_CLIENT_SECRET) {
  console.warn('SPOTIFY credentials missing — playlist analysis will fail');
}
if (!process.env.GEMINI_API_KEY) {
  console.warn('GEMINI_API_KEY missing — embedding generation will fail');
}
```

### 12.5 Job Status Polling

Frontend polls `GET /shades/:shadeId/analysis-status`. The endpoint returns the current `analysisStatus` field on the UserShade document. No BullMQ-specific status — the DB is the source of truth.

Frontend caps polling at **90 seconds**. After that, `useShadeAnalysisStatus` stops polling and exposes a `timedOut: true` flag so the UI can offer a retry path instead of spinning forever.

### 12.6 Worker File Conventions

Every worker file in `src/workers/` MUST:

1. **Register at top-level on import.** Call `makeWorker(name, processor)` at module scope — NOT inside an exported `setup()` function (such a function would never run, since `src/workers/index.js` only imports for side effects).

2. **Attach the four standard event listeners** to the returned worker instance so failures don't hide in `stderr`:

   ```js
   worker.on('active',    (job)      => console.log(`[${NAME}] active: ${job.id}`));
   worker.on('completed', (job)      => console.log(`[${NAME}] completed: ${job.id}`));
   worker.on('failed',    (job, err) => console.error(`[${NAME}] failed: ${job?.id} ${err?.message || err}`));
   worker.on('error',     (err)      => console.error(`[${NAME}] worker error:`, err));
   ```

3. **Write a terminal status to `UserShade` before rethrowing.** The frontend's source of truth is the DB, not the queue — a job that throws without flipping `analysisStatus` to `'failed'` makes the UI poll forever. Wrap the body in `try { … } catch (err) { await markFailed(userShadeId, err.message); throw err; }` and have `markFailed` swallow its own write errors with a CRITICAL log line (Mongo being down is the only thing that can make the write itself fail, and in that case we can't do better).

4. **Log job entry and exit** with the worker name prefix so the worker terminal is readable across four concurrent queues.

Same Redis URL must back both `server.js` (queue enqueue) and `worker.js` (worker dequeue), or jobs land in one Redis and never get picked up by the other. Both entry points `ping` Redis on startup and abort if it's unreachable.

---

## 13. Authentication & Authorization

- JWT issued on login, signed with `JWT_SECRET`, 7-day expiry
- Stored in frontend (Redux Persist) — see `FRONTEND_ARCHITECTURE.md`
- Sent as `Authorization: Bearer <token>` header
- `authenticate` middleware on every protected route
- **No role system.** All authenticated users have the same permissions. The only authorization checks are ownership-based (e.g., "you can only edit your own shades", "you can only see messages in conversations you're part of"). These checks live in services, not middleware.

**Public (unauthenticated) endpoints.** `POST /auth/register`, `POST /auth/login`, and the two geocoding-proxy routes `GET /geo/search` + `GET /geo/reverse` are reachable without a JWT. The geo routes are public because the LocationPicker runs on the Register page **before** any token exists — gating them behind `authenticate` would 401 every pin drop during sign-up. Because there's no `req.user` on these requests, the geo rate limit is keyed **per IP** (`geo:${req.ip}`, 60 req/min) rather than per user. The MapTiler key stays server-side and Redis caching is unchanged — only the auth requirement and the rate-limit key differ from authenticated routes. Tradeoff: a public proxy means anyone can burn MapTiler quota; the per-IP limit plus the 100K/month free tier covers MVP.

**Block list enforcement:** services like `connection.service.js` and `messaging.service.js` check the BlockList before allowing actions. A user X cannot send a connection request to user Y if Y has blocked X (or vice versa).

---

## 14. Rate Limiting

### 14.1 AI Match Quota — 5 per shade per 7d per user — **Parked (v1)**

> **Parked.** The `matching` module and its quota are not part of v2 (`PRODUCT.md` §11).
> Embeddings are still generated and stored against each filled shade so the feature can
> return later, but no v2 surface calls it. The sliding-window Redis counter documented below
> is a good pattern and is worth reusing for the Phase 4 submission limit (5 per user per day).

Implemented via the `rateLimit` middleware (§5.3) on the AI Match route:

```js
router.post('/:shadeId',
  authenticate,
  rateLimit({
    keyFn: (req) => `match_usage:${req.user._id}:${req.params.shadeId}`,
    limit: 5,
    windowSec: 7 * 24 * 60 * 60,
  }),
  ctrl.runMatch,
);
```

To expose "uses remaining" to the frontend, a separate read-only endpoint:

```js
// matching.controller.js
import asyncWrapper from '../../utils/asyncWrapper.js';
import ApiResponse from '../../utils/ApiResponse.js';
import * as MatchingService from './matching.service.js';

export const getUsage = asyncWrapper(async (req, res) => {
  const usage = await MatchingService.getUsage(req.user._id);
  res.json(new ApiResponse(200, usage));
});

// matching.service.js
import redis from '../../config/redis.js';

export const getUsage = async (userId) => {
  const shades = ['music', 'cinema', 'books'];
  const now = Date.now();
  const windowStart = now - 7 * 24 * 60 * 60 * 1000;

  const result = {};
  for (const shade of shades) {
    const key = `match_usage:${userId}:${shade}`;
    await redis.zremrangebyscore(key, 0, windowStart);
    const used = await redis.zcard(key);
    result[shade] = { used, limit: 5, remaining: Math.max(0, 5 - used) };
  }
  return result;
};
```

### 14.2 General API Rate Limit

Apply a sane global limit on top of route-specific limits via `express-rate-limit` or a similar Redis-backed middleware on `/api/v1/*`:
- 100 req/min per IP (anon)
- 300 req/min per authenticated user

---

## 15. Master Router (`src/routes/index.js`)

```js
import { Router } from 'express';
import authRoutes from '../modules/auth/auth.routes.js';
import userRoutes from '../modules/users/user.routes.js';
import shadeRoutes from '../modules/shades/shade.routes.js';
import globeRoutes from '../modules/globe/globe.routes.js';
import feedRoutes from '../modules/feed/feed.routes.js';
import matchingRoutes from '../modules/matching/matching.routes.js';
import connectionRoutes from '../modules/connections/connection.routes.js';
import messagingRoutes from '../modules/messaging/messaging.routes.js';
import moderationRoutes from '../modules/moderation/moderation.routes.js';

const router = Router();

router.use('/auth',          authRoutes);
router.use('/users',         userRoutes);
router.use('/shades',        shadeRoutes);
router.use('/globe',         globeRoutes);
router.use('/feed',          feedRoutes);
router.use('/matching',      matchingRoutes);
router.use('/connections',   connectionRoutes);
router.use('/conversations', messagingRoutes);
router.use('/moderation',    moderationRoutes);

export default router;
```

### Endpoint Summary

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create account, returns JWT |
| POST | `/auth/login` | Returns JWT |
| POST | `/auth/logout` | Invalidate (client-side discard for v1) |
| POST | `/auth/change-password` | Authenticated |
| GET | `/users/me` | Current user full profile |
| PATCH | `/users/me` | Update profile fields |
| PATCH | `/users/me/location` | Update location, triggers H3 recompute |
| GET | `/users/:username` | Public profile |
| POST | `/users/me/avatar` | Multipart upload |
| DELETE | `/users/me` | Hard delete account |
| GET | `/shades` | Shade definitions list |
| GET | `/shades/me` | Current user's filled shades |
| POST | `/shades/:shadeId/fill` | Manual fill |
| POST | `/shades/:shadeId/fill-from-link` | Queue external analysis (returns 202) |
| GET | `/shades/:shadeId/analysis-status` | Poll job status |
| PATCH | `/shades/:shadeId` | Update fill |
| DELETE | `/shades/:shadeId` | Remove shade |
| GET | `/globe?shade&zoom&bbox` | Cluster aggregation for viewport — **parked (v1)** |
| GET | `/globe/user/:userId?shade` | Single user's shade data — **parked (v1)** |
| GET | `/feed?shade&country&page&search` | List view — **parked (v1)** |
| GET | `/matching/usage` | Quota remaining per shade — **parked (v1)** |
| POST | `/matching/:shadeId` | Run match (rate-limited) — **parked (v1)** |
| POST | `/connections` | Send request |
| GET | `/connections/incoming` | Pending received |
| GET | `/connections/outgoing` | Pending sent |
| POST | `/connections/:id/accept` |  |
| POST | `/connections/:id/decline` |  |
| DELETE | `/connections/:id` | Revoke or end |
| GET | `/conversations` | List |
| GET | `/conversations/:id/messages?before` | Paginated |
| POST | `/conversations/:id/messages` | Send message |
| POST | `/moderation/block/:userId` |  |
| DELETE | `/moderation/block/:userId` |  |
| GET | `/moderation/blocked` | List of blocked users |
| POST | `/moderation/reports` | File a report |

### Planned v2 endpoints (design only — Phases 3–5)

| Method | Path | Auth | Phase | Description |
|---|---|---|---|---|
| GET | `/events?from&to&shade` | **public** | 3 | Visible events in a time window, optionally one shade |
| GET | `/events/:id` | **public** | 3 | Single event detail |
| POST | `/events/:id/going` | user | 3 | "I'm in" — adds to plans, increments `goingCount` |
| DELETE | `/events/:id/going` | user | 3 | Undo "I'm in" |
| GET | `/me/plans` | user | 3 | Saved upcoming events, past ones collapsed |
| GET | `/localities` | **public** | 5 | Static NCR locality list (§23) |
| POST | `/events/submissions` | user | 4 | Public submission → lands as a draft |
| GET | `/admin/events` | admin | 4 | Review queue, filterable by status/origin |
| POST | `/admin/events` | admin | 4 | Create an event directly |
| PATCH | `/admin/events/:id` | admin | 4 | Edit / publish / reject |
| POST | `/admin/events/import` | admin | 4 | Paste a link or caption → Gemini extraction → draft |
| GET | `/people?shade` | user | 5 | Locality-grouped people counts for one shade |
| GET | `/people/locality/:id?shade` | user | 5 | People in one locality for that shade |

`GET /events` and `GET /events/:id` are the only endpoints in the system that are deliberately
public alongside auth — browsing events never requires login (`PRODUCT.md` §3.1). They must
therefore never leak anything user-identifying.

---

## 15.1 API Documentation & Postman Collection

The Postman collection at `backend/postman/shades-api.postman_collection.json` is the live, executable reference for the API. It is maintained alongside the code — every time a route is added, modified, or removed, the collection is updated in the same commit.

Rules:
- Every endpoint in §15 must have a corresponding Postman request in the collection
- Requests are organised into folders by module
- Auth requests include a test script that saves the JWT to the `token` collection variable on success
- Dynamic IDs (`connection_id`, `conversation_id`, etc.) are referenced as `{{variable}}` and saved by predecessor requests' test scripts where possible
- The accompanying environment file `shades-local.postman_environment.json` sets `base_url` and other vars for local development
- This collection is auto-maintained — do not edit it directly in Postman if the changes are not also reflected in code. Edit the JSON, commit it.

---

## 16. App Setup (`src/app.js`)

```js
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import morgan from 'morgan';
import rateLimit from 'express-rate-limit';
import RedisStore from 'rate-limit-redis';
import redis from './config/redis.js';
import routes from './routes/index.js';
import errorHandler from './middlewares/errorHandler.js';
import { corsOrigin } from './config/env.js';

const app = express();

app.use(helmet());
app.use(cors({ origin: corsOrigin, credentials: true }));
app.use(morgan('dev'));
app.use(express.json({ limit: '1mb' }));
app.use(express.urlencoded({ extended: true }));

// Global rate limit
app.use(rateLimit({
  store: new RedisStore({ sendCommand: (...args) => redis.call(...args) }),
  windowMs: 60 * 1000,
  max: 300,
}));

app.use('/api/v1', routes);

app.use((req, res) => res.status(404).json({ success: false, message: 'Route not found' }));
app.use(errorHandler);

export default app;
```

---

## 17. Core Coding Rules (Non-Negotiable)

### DO

- Use ES Module syntax (`import` / `export`) for everything. Include the `.js` extension on all relative imports (e.g. `import x from './foo.js'`)
- When adding, modifying, or removing a route, update `backend/postman/shades-api.postman_collection.json` in the same change
- New API features → `src/modules/<feature>/` with routes/controller/service split
- DB access → only in services, never in controllers
- External API calls → `src/services/external/<provider>.js`
- Background work → BullMQ queue + worker, never block an HTTP request
- Embeddings → only via `services/embedding`
- Cluster queries → only via `globe.service.js` (with Redis cache)
- Throw `ApiError` for all known failure modes; let `errorHandler` format the response
- Return `ApiResponse` for all success responses
- Use `asyncWrapper` on every async controller
- Validate every request body via Joi schema at the route level
- Scope all queries to `userId` where applicable (the equivalent of the reference's `schoolId` rule)
- Use `.lean()` for read-only Mongoose queries

### DO NOT

- Don't use `require()` or `module.exports` anywhere — pure ESM only. No mixed-syntax files.
- Don't leave the Postman collection stale — out-of-sync API docs are worse than no docs
- Call external APIs synchronously from controllers — queue a job
- Call the Gemini SDK from anywhere other than `services/embedding/providers/gemini.js`
- Hardcode shade-specific logic outside `modules/shades/definitions/<shade>.js`
- Put any rate-limit logic in services — it lives in middleware
- Use TypeScript
- Use `console.log` in production code — use `morgan` for HTTP logs, add `winston` later if needed
- Persist AI Match usage in MongoDB — Redis is the source of truth
- Add a websocket layer "just in case" — v1 is poll-based per `PRODUCT.md`
- Send raw Mongoose docs to the client — strip sensitive fields (`passwordHash`, hidden `socialHandles` for non-connections, etc.) in the service before returning

### Naming Conventions

| Item | Convention | Example |
|---|---|---|
| Files | camelCase | `shade.service.js`, `cosineSimilarity.js` |
| Mongoose models | PascalCase singular | `User`, `UserShade` |
| Collections | lowercase plural (auto by Mongoose) | `users`, `usershades` |
| Constants | SCREAMING_SNAKE | `ZOOM_TO_H3`, `AI_MATCH_WINDOW_SEC` |
| Routes | kebab-case | `/fill-from-link`, `/analysis-status` |
| Queues | kebab-case | `spotify-analysis`, `embedding-generate` |
| Redis keys | colon-separated | `clusters:music:3:abcd`, `match_usage:userId:music` |
| Job names | kebab-case | `analyze`, `embed` |

---

## 18. Recommended Packages

```json
{
  "dependencies": {
    "express": "^4.18.x",
    "mongoose": "^8.x",
    "ioredis": "^5.x",
    "bullmq": "^5.x",
    "axios": "^1.x",
    "@google/generative-ai": "^0.x",
    "rss-parser": "^3.x",
    "h3-js": "^4.x",
    "bcryptjs": "^2.4.x",
    "jsonwebtoken": "^9.x",
    "joi": "^17.x",
    "cors": "^2.x",
    "helmet": "^7.x",
    "morgan": "^1.x",
    "express-rate-limit": "^7.x",
    "rate-limit-redis": "^4.x",
    "multer": "^1.x",
    "@aws-sdk/client-s3": "^3.x",
    "dotenv": "^16.x"
  },
  "devDependencies": {
    "nodemon": "^3.x",
    "concurrently": "^8.x"
  }
}
```

---

## 19. Scripts (`package.json`)

```json
{
  "scripts": {
    "dev": "nodemon server.js",
    "worker:dev": "nodemon worker.js",
    "dev:all": "concurrently \"npm:dev\" \"npm:worker:dev\"",
    "start": "node server.js",
    "worker": "node worker.js"
  }
}
```

In production, `start` and `worker` run as separate services / containers.

---

## 20. Operational Notes

- **Index sync** — `server.js` calls `Model.createIndexes()` on every boot for every model, in parallel via `Promise.all`. Idempotent and safe; without it, Mongoose creates indexes lazily and the first queries may run unindexed until each collection sees its first write.
- **Redis must be reachable from both `server` and `worker` processes.** Use a managed instance or shared docker-compose service.
- **Spotify token cache** is global (one token serves all requests). Don't rebuild per-user.
- **MapTiler** free tier is 100K geocoding requests + 100K map loads/month. Watch the dashboard if traffic spikes; the in-Redis forward/reverse caches absorb most repeat queries already.
- **H3 cells** are strings (e.g., `'89283082837ffff'`). Indexed as plain strings in Mongoose — no special index type needed.
- **Embeddings** are stored as plain `[Number]` arrays. MongoDB has native vector search (Atlas Vector Search) but for MVP-scale, in-memory cosine similarity over a few thousand users is fast enough. Migrate later if needed.

---

## 21. The `events` Module — **design only (Phase 3–4)**

Events are the primary content of v2. The module follows the existing
`routes → controller → service → model` convention exactly; nothing new is invented here
structurally.

```
src/modules/events/
├── event.routes.js
├── event.controller.js
└── event.service.js
src/models/Event.js
src/validation/eventSchema.js
```

### 21.1 `models/Event.js`

Per `PRODUCT.md` §6.1:

| Field | Type | Notes |
|---|---|---|
| `title` | String, required, ≤ 90 | |
| `shade` | String, required, enum of the 8 shade ids | |
| `description` | String, ≤ 400 | Optional |
| `startsAt` | Date, required | Stored UTC, displayed IST |
| `endsAt` | Date | Optional; **absent means `startsAt + 3h`** |
| `venueName` | String, required | |
| `area` | String | Locality or area name, e.g. "Hauz Khas" |
| `location` | GeoJSON Point, required | Must fall inside the NCR boundary |
| `price` | `{ kind: 'free' \| 'paid' \| 'unknown', amountInr?: Number }` | |
| `organiserHandle` | String | e.g. "@lodhi.runners" |
| `sourceUrl` | String (URL) | Original post or ticket page |
| `status` | enum `draft` \| `published` \| `rejected`, default `draft` | **Expiry is derived, never stored** |
| `origin` | enum `admin` \| `submission` \| `import` \| `bot` | |
| `submittedBy` | ObjectId → User | Set for submissions |
| `goingCount` | Number, default 0 | Denormalised count of "I'm in" |

**No poster images are stored or rehosted** — link to `sourceUrl` instead. This is a product
rule (`PRODUCT.md` §6.2), and it also keeps us clear of image rights.

### 21.2 The visibility rule

One rule, applied in the service layer, never duplicated in controllers:

```
visible  ⇔  status === 'published'  AND  (endsAt ?? startsAt + 3h) > now
```

Because `endsAt` is optional, the "+3h" fallback has to be expressed in the query rather than
assumed. Two workable shapes:

- an `$or` of (`endsAt` exists and `> now`) / (`endsAt` missing and `startsAt > now - 3h`), or
- a Mongoose pre-save hook that always materialises `endsAt`, keeping reads simple.

Whichever is chosen, it must live in exactly one place. **Expired events never appear** — not
in the public list, not in a cluster, not in plans' upcoming section.

### 21.3 Indexes

```js
eventSchema.index({ location: '2dsphere' });          // map viewport / NCR containment
eventSchema.index({ status: 1, startsAt: 1 });        // the visibility query
eventSchema.index({ shade: 1, startsAt: 1 });         // shade-filtered time windows
```

### 21.4 Duplicate check on create

Per `PRODUCT.md` §6.2, an event is flagged as a **possible duplicate** — not rejected — when
all of these hold against an existing event:

- same `shade`, and
- `startsAt` within ±90 minutes, and
- venue within 300 m (`$near` on the `2dsphere` index), and
- a similar title.

The flag surfaces as a warning in the admin review queue. A human decides. Title similarity
needs a defined comparison; that is an open question in `ROADMAP.md`.

### 21.5 Time windows

The three filters in `PRODUCT.md` §4.3 are all IST and all computed server-side from `from` /
`to` query params, so the client never has to reason about timezone boundaries:

| Filter | Window (IST) |
|---|---|
| Tonight | now → 05:00 next day |
| Tomorrow | 05:00 → 05:00 |
| This weekend | Fri 17:00 → Mon 05:00 |

---

## 22. Roles & Admin Authorisation — **design only (Phase 4)**

v1 has no notion of privilege: every authenticated user is equivalent. The admin panel needs
one.

- Add `role` to `User`: `enum ['user', 'admin']`, default `'user'`, and never settable through
  any public endpoint — no `PATCH /users/me` path may write it. Promotion is a manual DB
  operation for now.
- Add `middlewares/requireRole.js`:

```js
// Usage: router.get('/admin/events', authenticate, requireRole('admin'), ctrl.list);
const requireRole = (...roles) => (req, res, next) => {
  if (!req.user || !roles.includes(req.user.role)) {
    return next(new ApiError(403, 'Forbidden'));
  }
  next();
};
```

It must run **after** `authenticate`, since it reads `req.user`. Every `/admin/*` route carries
both. A 403 (not 404) is correct here: the caller is authenticated, just not permitted.

---

## 23. Locality Model — **design only (Phase 5)**

v2's privacy model changes shape. In v1 a user's exact pin coordinates appeared on the globe at
maximum zoom. In v2, **people are never pinpointed** (`PRODUCT.md` §9): a person sits at the
centroid of their chosen locality.

- A **static NCR locality list** — `{ id, name, centroid: [lng, lat], district }` — served by
  the backend at `GET /localities`. Static because NCR localities do not change week to week,
  and a fixed list keeps centroids stable, which matters: a shifting centroid would move
  every dot in that locality.
- `User` gains `localityId`. The exact `location` coordinates are **not stored for people in
  v2**; if a pin is dropped during signup it is snapped to the nearest locality first, and only
  the locality is persisted.
- The people API returns locality-grouped counts and never coordinates. `GET /people?shade`
  returns one bubble per locality with a count; `GET /people/locality/:id?shade` lists the
  people in it. Neither response may contain a lat/lng for a person.
- Viewing the people layer for a shade requires having filled that shade — enforced
  server-side, not just hidden in the UI.

Note this supersedes, for people, the H3 machinery in §11. Events keep real coordinates (a
venue is a public place); people do not.

Migration consideration: existing v1 users have exact coordinates and no `localityId`. A
migration must snap each to its nearest locality and unset the stored point. Note that
`docs/archive/PROJECT_STATE_v1.md` §5.5 records an existing unfinished `locationPlaceName`
backfill — worth folding into the same migration.

---

*All AI agents working on this codebase must read this file before generating any backend code. Product rules live in `PRODUCT.md`; frontend patterns live in `FRONTEND_ARCHITECTURE.md`.*
