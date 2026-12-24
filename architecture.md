# PURI AI 2.0 — Android Client & Orchestration Architecture

## Overview
The **Puri** Android app is a native Kotlin + Jetpack Compose client connected directly to the live **Puri Unified Gateway** (`https://puri-ai-production.up.railway.app`).

```text
USER
  |
  v
Jetpack Compose UI (PuriApp / ChatComposer / SafeguardsHubSheet)
  |
  v
PuriViewModel (StateFlow<PuriUiState>)
  |-- Pre-flight Safeguards (PuriSafeguards)
  |     |-- Prompt injection detection
  |     |-- Private data & credential leak gate (API keys, passwords, cards, IDs)
  |     |-- Secure attachment validation (allowlist, 15 MB cap, sanitized names)
  |     |-- Action Agent confirmation gate
  |
  |-- Intent Detection & Orchestrator (PuriOrchestrator)
  |     |-- Specialised Agents: Research, Code, Business, Agriculture, Action
  |     |-- Routing Preference: Auto, General, Code & Architecture, Deep Reasoning, Image
  |     |-- Independent Review Delegation (Smart / Always / Off)
  |     |-- Deterministic Local Verification (completeness, code balance, security, topic match)
  |
  |-- Opt-in User Memory & Workspaces (UserMemoryStore — local, redacted, off by default)
  |-- Redacted Local Audit & Metrics (AuditLogStore — no raw secrets or chat text)
  |
  v
PuriRepository (OkHttp + Retrofit + Moshi + Keystore AES-256-GCM CookieJar)
  |-- HTTPS-only transport (cleartext disabled)
  |-- X-Requested-With: puri CSRF header
  |-- Single retry fallback on transient 502/503/504/IOException
  |
  v
Puri Railway Backend Gateway (/api/auth/*, /api/conversations/*, /api/chat, /api/multimedia/*)
  |-- Server-side API keys (OpenAI + Google Gemini)
  |
  v
ONE Unified Puri AI Response (+ collapsible Pipeline Trace pill)
```

## Security & Privacy Safeguards
- **No hardcoded provider API keys:** OpenAI, Gemini, Blackbox AI, and Microsoft AI keys remain strictly server-side.
- **Encrypted sessions:** Session cookies are encrypted at rest with Android Keystore AES-256-GCM in `puri_secure_session.xml` (excluded from Auto Backup and device transfer).
- **Backup exclusions:** `puri_audit_log.xml` and `puri_user_memory.xml` are also excluded from cloud backup and device transfer.
- **Zero storage permissions:** Media and documents use Android Photo Picker (`PickVisualMedia`) and Storage Access Framework (`OpenDocument`).
- **Scratch review isolation:** Independent second-pass reviews run with `conversationId = null` and delete their temporary server conversation immediately in a `finally` block so the user always has one unified thread.

## Backend Roadmap Notes
This repository contains the Android client. Server-side migrations (Java 21 / Spring Boot / PostgreSQL / Redis / pgvector / OpenTelemetry / Blackbox AI & Microsoft AI adapters) belong in the separate backend service repository hosted on Railway.
