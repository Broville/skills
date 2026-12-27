---
name: "cloudflare-deploy"
description: "Deploy applications and infrastructure to Cloudflare using MCP tools (primary) or Wrangler CLI (fallback). Covers Workers, Pages, KV, D1, R2, Queues, Vectorize, and AI Gateway."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"User asks to deploy to Cloudflare or set up Cloudflare infrastructure\",\"User asks to create, update, or manage Cloudflare Workers, Pages, KV, D1, R2, Queues, Vectorize, or AI Gateway\",\"User mentions Cloudflare Workers, Pages Functions, or edge deployment\",\"User asks to configure Cloudflare routing, CORS, environment variables, or bindings\",\"User wants to manage Cloudflare account resources via API\"]"
  inputs: "[{\"name\":\"cloudflare_target\",\"description\":\"Exact account/project, environment, resource and scoped approved operation\",\"required\":true}]"
  outputs: "[{\"name\":\"deployment_evidence\",\"description\":\"Verified resource or version result with access and limitations\"}]"
  tags: "[\"cloudflare\",\"workers\",\"pages\",\"deployment\",\"edge-computing\",\"serverless\",\"devops\",\"mcp\"]"
  related-skills: "[\"deployment-procedures\",\"frontend-ui-engineering\"]"
  aliases: "[\"cloudflare\"]"
---

# Cloudflare Deploy

> This skill absorbs and supersedes the external skill 'cloudflare' from hoodini/ai-agents-skills. See the history in this repo's PR for the merge commit.

## Description

Deploy applications and manage infrastructure on the Cloudflare platform. This skill supports two paths for interacting with Cloudflare:

1. **Connected Cloudflare Tools (Primary)** — Use a connected Cloudflare integration when the current host exposes resource search and execution capabilities. Inspect the host's tool descriptions and argument schemas; names differ across agents and plugins.

2. **Wrangler CLI (Fallback)** — Use `wrangler` when MCP tools are not available. Requires approved existing scoped authentication; credential setup/login only with explicit authorization.

## Quick Decision Tree

### "I need to run code"
- **Serverless functions at the edge** → Workers
- **Full-stack web app with Git deploys** → Pages
- **Stateful coordination/real-time** → Durable Objects
- **Scheduled tasks (cron)** → Cron Triggers on Workers

### "I need to store data"
- **Key-value store (config, sessions, cache)** → KV
- **Relational SQL (SQLite)** → D1
- **Object/file storage (S3-compatible)** → R2
- **Message queue (async processing)** → Queues
- **Vector embeddings (AI/semantic search)** → Vectorize

### "I need AI"
- **Run inference (LLMs, embeddings)** → Workers AI
- **Gateway for any AI provider** → AI Gateway

## Steps

Verify exact account, project, environment, cost and immutable build before writes. Use the authorized connector or workspace-pinned Wrangler binary; do not let unpinned npx download tooling. Commands below are illustrative; run only the explicitly requested resource/version operation, not the whole menu. Creation, deployment, secrets, routes, DNS, deletion, traffic promotion and paid resources each require their appropriate authorization. Preserve existing access. Preview build/diff and verify real deployment version, health and route before reporting ready.

### 1. Choose your interaction path

**If connected Cloudflare tools are available** and expose the required operation:
- Proceed with **MCP path**

**If MCP tools are NOT available**:
- Proceed with **Wrangler CLI path** (`wrangler`)

### 2. Deploy a Worker

#### Wrangler CLI Path
```bash
wrangler init my-worker
cd my-worker
wrangler deploy
wrangler secret put MY_SECRET
```

### 3. Deploy a Pages project
```bash
wrangler pages deploy ./dist --project-name=my-site
wrangler pages project create my-site --production-branch=main
```

### 4. Create and use KV namespace
```bash
wrangler kv namespace create "my-kv-namespace"
wrangler kv key put --namespace-id=<NAMESPACE_ID> "my-key" "my-value"
wrangler kv key get --namespace-id=<NAMESPACE_ID> "my-key"
```

### 5. Create a D1 database
```bash
wrangler d1 create my-d1-db
wrangler d1 execute my-d1-db --command="SELECT * FROM users"
wrangler d1 execute my-d1-db --file=schema.sql
```

### 6. Create an R2 bucket
```bash
wrangler r2 bucket create my-bucket
wrangler r2 object put my-bucket/my-file.txt --file=./local-file.txt
```

### 7. Create a Queue
```bash
wrangler queues create my-queue
```

### 8. Create a Vectorize index
```bash
wrangler vectorize create my-vector-index --dimensions=768 --metric=cosine
```

## Advanced Services

### Workers AI

Use Workers AI to run machine-learning inference directly from a Worker.

```bash
# Add the Workers AI binding to wrangler.toml
[[ai]]
binding = "AI"
```

```typescript
// Example: run an LLM inference in a Worker
export default {
  async fetch(request, env): Promise<Response> {
    const response = await env.AI.run('@cf/meta/llama-3-8b-instruct', {
      messages: [
        { role: 'system', content: 'You are a helpful assistant.' },
        { role: 'user', content: 'What can Workers AI do?' }
      ]
    });
    return new Response(JSON.stringify(response));
  }
};
```

### Pages Functions

Pages Functions let you add server-side code to a Pages project with per-request edge functions.

```bash
# Create a function file in your Pages project
mkdir -p functions/api
```

```typescript
// functions/api/hello.ts
export const onRequest: PagesFunction = async (context) => {
  return new Response(JSON.stringify({ hello: 'world' }), {
    headers: { 'content-type': 'application/json' }
  });
};
```

### R2 examples

R2 provides S3-compatible object storage. Common patterns include upload, download, and presigned URLs.

```bash
# Upload a local file to R2
wrangler r2 object put my-bucket/my-file.txt --file=./local-file.txt

# Download an object to a local file
wrangler r2 object get my-bucket/my-file.txt --local=./downloaded-file.txt

# List objects in a bucket
wrangler r2 object list my-bucket
```

```typescript
// Example: read an object from R2 inside a Worker
export default {
  async fetch(request, env): Promise<Response> {
    const object = await env.MY_BUCKET.get('my-file.txt');
    if (!object) return new Response('Not found', { status: 404 });
    return new Response(object.body);
  }
};
```

## Pitfalls

- **CORS errors on Workers**: Add appropriate CORS headers to all Worker responses
- **Environment variables vs secrets**: Use `wrangler secret put` for sensitive values. Use `[vars]` in `wrangler.toml` for non-sensitive config
- **KV eventual consistency**: KV reads may be stale for up to 60 seconds globally. Use D1 for strongly consistent state
- **Worker script size limits**: Free plan Workers have a 1MB script size limit (10MB paid)
- **R2 bucket names must be globally unique**: Like S3, R2 bucket names share a global namespace
- **Wrangler version mismatch**: Use the reviewed project-pinned Wrangler version, checking installed CLI help
- **Missing bindings in Worker**: If a Worker references a binding not in `wrangler.toml`, it will fail at runtime with ReferenceError
- **Vectorize index dimensions**: Must match the output dimensions of the embedding model used

## Verification

1. **Verify authentication**: `wrangler whoami`
2. **Verify Worker**: `wrangler deployments list --name=my-worker`
3. **Check Worker responding**: `curl -s https://my-worker.<subdomain>.workers.dev | head -5`
4. **List KV namespaces**: `wrangler kv namespace list`
