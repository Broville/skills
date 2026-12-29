# Backend Optimization Patterns

Only apply a pattern after profiling establishes the specific bottleneck. Examples are illustrative and must be adapted to the project's authorized stack.

#### N+1 Queries (Backend)

```typescript
// BAD: N+1 — one query per task for the owner
const tasks = await db.tasks.findMany();
for (const task of tasks) {
  task.owner = await db.users.findUnique({ where: { id: task.ownerId } });
}

// GOOD: Single query with join/include
const tasks = await db.tasks.findMany({
  include: { owner: true },
});
```

#### Unbounded Data Fetching

```typescript
// BAD: Fetching all records
const allTasks = await db.tasks.findMany();

// GOOD: Paginated with limits
const tasks = await db.tasks.findMany({
  take: 20,
  skip: (page - 1) * 20,
  orderBy: [{ createdAt: 'desc' }, { id: 'desc' }], // stable tiebreaker
});
```

#### Missing Caching (Backend)

```typescript
// Only public, viewer-invariant, frequently-read and rarely-changed configuration
const CACHE_TTL = 5 * 60 * 1000; // 5 minutes
let cachedConfig: AppConfig | null = null;
let cacheExpiry = 0;

async function getAppConfig(): Promise<AppConfig> {
  if (cachedConfig && Date.now() < cacheExpiry) {
    return cachedConfig;
  }
  cachedConfig = await db.config.findFirst();
  cacheExpiry = Date.now() + CACHE_TTL;
  return cachedConfig;
}

// HTTP caching headers for static assets
app.use('/static', express.static('public', {
  maxAge: '1y',           // Cache for 1 year
  immutable: true,        // Never revalidate (use content hashing in filenames)
}));

// Public API data ONLY; never apply to private, personalized or permission-dependent responses.
res.set('Cache-Control', 'public, max-age=300'); // 5 minutes
```

#### Query Plans And Index Costs

Inspect the actual query plan before and after; use a read-only or safe representative target, since EXPLAIN ANALYZE executes the query. Check selectivity, observed vs estimated rows and sort nodes; refresh statistics where appropriate, then choose any index against the actual predicate/order shape, expression and selectivity. Leading wildcards or low-selectivity columns may not benefit from a normal index; every added index has write/storage costs. Do not execute schema changes or maintenance on a live system without the required authority.

#### Connection Pool Saturation

If all endpoints slow while database sessions wait, inspect pool acquisition wait time, active connections and contention. One pool per process, sized so aggregate maximum stays below the database connection ceiling; do not hide queues by raising the limit. On autoscaled services consider an approved connection proxy only after measurement.

#### Cache Correctness

Cache only measured, expensive, frequently re-read, sufficiently stable data. Include each response-changing input in the cache key (tenant, locale, viewer/permissions, flags), set an explicit invalidation policy and acceptable staleness window, and coalesce concurrent misses where needed. Never serve private data through a shared public cache or cache correctness-critical freshness (permissions, balances, inventory at checkout). Recheck authorization and correctness throughout; faster wrong data is not an improvement.
