---
name: "osint-investigation"
description: "Conduct bounded public-records corporate and institutional due diligence with primary sources, entity resolution, confidence tiers, and traceable evidence. Use for public filings, contracts, sanctions, and organization relationships; avoid unsupported allegations and personal targeting."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks to \\\"follow the money\\\" or investigate government contracts, lobbying, or sanctions\",\"User wants corporate due diligence — who controls a company, where it is incorporated, board members, filings\",\"User asks about sanctions screening, offshore leaks, or pay-to-play patterns\",\"User wants to find property records, court records, or web archives for an entity\",\"User requests multi-source entity resolution with confidence scoring\",\"User asks \\\"what's been said about X\\\" in news or Wikipedia\"]"
  inputs: "[{\"name\":\"organization_scope\",\"description\":\"Entity, jurisdiction, time range and permitted public-record purpose\",\"required\":true}]"
  outputs: "[{\"name\":\"evidence_ledger\",\"description\":\"Corroborated facts, confidence tiers, unresolved contradictions\"}]"
  tags: "[\"public-records\",\"due-diligence\",\"evidence\"]"
  related-skills: "[\"domain-intel\"]"
---

# Public Records Investigation

## Description

Research public corporate and institutional records for a defined legitimate purpose. Identify entities and corroborate claims across primary records. Do not infer wrongdoing from association or timing alone. This package supplies a reusable research workflow, not executable source-fetching clients.

## Prerequisites

- Exact entity, jurisdiction, time period, purpose and permitted audience. Prefer corporate/organizational identifiers (company number, CIK, LEI) to personal names.
- Available authorized connectors or public primary sources; verify current API terms, data availability, rate limits and cost before using a source.

## Steps

1. Select the relevant public sources, not every database:
   - SEC EDGAR (US public filings); USAspending (federal awards); Senate lobbying disclosure (lobbying registrations/reports); Treasury OFAC (sanctions lists).
   - Official corporate registries, court dockets or agency publications where relevant. Use ICIJ or news databases only as leads and verify claims with primary evidence.
2. Search with the official source interface or documented API, retrieve only necessary records, record exact source URL/record ID, date, retrieval time and query fields. Never mass scrape without authorization, bypass access limits or acquire sensitive personal contact/home data.
3. Resolve names using stable IDs, jurisdiction and period. Label exact ID matches, stronger corroborated matches, and ambiguous leads; preserve conflicts rather than merging automatically.
4. Create a local evidence ledger with columns: claim, entity ID, source/record ID, event date, observation, limitation, confidence, and corroboration. Record no-result/blocked cases separately.
5. Assess timing only when a defined dataset, method and plausible comparison exist. Correlation or small p-value does not establish wrongdoing or identify causal direction. State alternative explanations.
6. Deliver a proportionate report, separating facts, inferences and open questions. Do not contact people, share sensitive records or publish allegations without explicit approval; the user decides any next investigation.

## Pitfalls

- Common names and subsidiaries create false matches. Confirm authoritative IDs and jurisdiction.
- Public source records may be outdated, incomplete or disputed.
- Sanctions database matches need exact identity and status; names alone are insufficient.
- Avoid searching for or assembling private personal addresses, family relationships, or contact information unrelated to legitimate public-record scope.

## Verification

- Create two small synthetic company datasets with exact ID match, same-name collision and missing ID; verify only exact/corroborated matches are confirmed.
- Every real reported claim traces to a primary document or is explicitly marked as unverified inference, and material contrary evidence is included.
- Verify current sources rather than stale scraped summaries; record unavailable sources transparently.

## Cross-References

[SEC APIs](https://www.sec.gov/edgar/sec-api-documentation), [USAspending API](https://api.usaspending.gov/), [Senate LDA](https://lda.senate.gov/), [OFAC Sanctions List Service](https://ofac.treasury.gov/sanctions-list-service); `domain-intel`.
