---
name: "github-actions-templates"
description: "Production-ready GitHub Actions workflow patterns for CI/CD — testing, Docker, K8s deploy, security scanning, and reusable workflows"
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.2"
  platforms: "[\"linux\",\"macos\"]"
  triggers: "[\"Setting up CI/CD with GitHub Actions\",\"Creating automated testing workflows\",\"Building and pushing Docker images\",\"Deploying from GitHub Actions\",\"Running security scans in CI pipelines\"]"
  inputs: "[{\"name\":\"pipeline_context\",\"description\":\"Repository stack, desired workflow and permissions\",\"required\":true}]"
  outputs: "[{\"name\":\"workflow_template\",\"description\":\"Reviewed YAML template and validation evidence before enabling\"}]"
  tags: "[\"github-actions\",\"ci-cd\",\"workflow\",\"testing\",\"docker\",\"security\"]"
  related-skills: "[\"deployment-procedures\",\"code-review-checklist\"]"
---

# GitHub Actions Templates

## Description

Create secure, reusable GitHub Actions workflows for testing, building, scanning, and deployment. Start from the repository's bundled templates, then adapt them to the project's languages, permissions, environments, and release controls.

## Security Note: Pin Action Versions

**Always pin GitHub Actions to a verified full-length commit SHA.** Never use `@master` or `@main`.

A Node.js runtime declared by an action's `runs.using` is separate from the application version selected by `actions/setup-node`. Check the exact released action's `action.yml` or `action.yaml`, including nested composite actions and reusable workflows. Select `node24` for JavaScript actions; Docker/composite actions do not themselves declare a Node runtime. Recursively verify composite descendants. Confirm the pinned release's minimum runner version (Node 24 actions generally require runner 2.327.1 or newer; individual releases may require a later version). Upgrade self-hosted runners as needed; never suppress the warning by changing the application test matrix or forcing the runtime through an environment variable.

```yaml
# Use a verified immutable commit rather than a mutable branch or version tag.
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

## Pattern 1: Test Workflow

```yaml
name: Test
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node-version: [18.x, 20.x]
    steps:
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
      with:
        node-version: ${{ matrix.node-version }}
        cache: 'npm'
    - run: npm ci
    - run: npm run lint
    - run: npm test
    - uses: codecov/codecov-action@84b928902c8a96b3233d9019a0c1384c2a593d32 # v7.2.0
      with:
        files: ./coverage/lcov.info
        token: ${{ secrets.CODECOV_TOKEN }}
```

## Pattern 2: Build and Push Docker Image

```yaml
name: Build and Push
on:
  push:
    branches: [main]
    tags: ['v*']

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    - uses: docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550 # v4.8.0
      with:
        registry: ${{ env.REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    - uses: docker/metadata-action@dc802804100637a589fabce1cb79ff13a1411302 # v6.2.0
      id: meta
      with:
        images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
    - uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc # v7.4.0
      with:
        context: .
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        cache-from: type=gha
        cache-to: type=gha,mode=max
```

## Pattern 3: Security Scanning

```yaml
name: Security Scan
on:
  push:
    branches: [main]
  schedule:
    - cron: '0 6 * * 1'

jobs:
  security:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    - uses: aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25 # v0.36.0
      with:
        scan-type: 'fs'
        scan-ref: '.'
    - run: npm audit --audit-level=high
      continue-on-error: true
```

## Steps to Create a New Workflow

1. Identify the workflow type — test, build, deploy, or scan
2. Create the YAML file in `.github/workflows/`
3. Pin all action versions to verified full-length commit SHAs; inspect action metadata and nested dependencies for Node 24 compatibility
4. Set required secrets in repo Settings > Secrets
5. Test on a feature branch first
6. Review security — check permissions and secret handling
7. Merge to main only after verifying on feature branch

## Pitfalls

1. **Using `@master` for actions** — Mutable tags can be changed. Always pin versions.
2. **Overly broad permissions** — Use `permissions:` block for minimum required access.
3. **Unpinned Docker image tags** — Use specific digests: `docker://alpine@sha256:abc...`
4. **Missing `CODECOV_TOKEN`** — supply the token required by the repository’s configured Codecov upload mode.
5. **Not testing workflow changes** — Push to feature branch first.
6. **Confusing the action runtime with the toolchain** — Preserve the project’s Node test matrix; check `runs.using` on the pinned JavaScript actions and verify runner compatibility.

## Verification

1. **Workflow syntax valid**: `actionlint .github/workflows/your-workflow.yml`
2. **All actions pinned**: inspect every external `uses:` for a verified 40-character commit SHA and verify the exact released JavaScript action metadata, including composite descendants, declares `node24`.
3. **Workflow runs**: `gh workflow run your-workflow.yml && gh run list --workflow=your-workflow.yml`

### Safe Adoption

These are templates for review, not enabled workflows. Resolve dependencies to exact verified immutable commits/images and review upstream security advisories (including [Trivy release notice](https://github.com/aquasecurity/trivy-action/releases)); the legacy Semgrep Action is archived, use an approved local/current Semgrep runtime and reviewed configuration. Provision required scanner/runtime explicitly on a disposable runner; do not assume hosted runners contain them. Avoid injecting GitHub expressions into shell source: use environment variables quoted at invocation. Restrict job permissions, no untrusted PR code with secrets or privileged self-hosted runners, and never upload SARIF or enable scheduled/active staging scans without destination and scope approval. Test generated templates via static syntax, local fixture, then a feature branch with actual applicable checks; do not claim readiness from YAML validity alone.
