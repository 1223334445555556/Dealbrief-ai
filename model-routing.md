# PURI AI 2.0 — Model Routing & Capability Registry

## Capability Profile Model
Every adapter is modeled with `ProviderProfile`:
- `provider`: Human-readable provider or gateway name
- `model`: Configured model identifier or server-managed status
- `capabilities`: Supported lanes (`chat`, `vision`, `documents`, `image_generation`, `reasoning`, `coding`)
- `available`: Whether this Android client can invoke the adapter directly today
- `statusNote`: Honest live status

## Current Live vs. Planned Adapters
| Adapter | Status | Notes |
| --- | --- | --- |
| **Puri Unified Gateway** | Live | Connected via HTTPS (`puri-ai-production.up.railway.app`). Routes chat, vision, document analysis, and image generation. |
| **OpenAI Adapter** | Server-side | Configured behind the Puri Gateway; no client key stored. |
| **Google Gemini Adapter** | Server-side | Configured behind the Puri Gateway; no client key stored. |
| **Blackbox AI Adapter** | Planned | Requires server-side adapter & API key on backend. |
| **Microsoft AI Adapter** | Planned | Requires server-side adapter & API key on backend. |

## Routing Flow (`PuriOrchestrator`)
1. **Attachments:** Images route to `/api/multimedia/analyze-image`; PDF/TXT/MD route to `/api/multimedia/analyze-document` with untrusted-data framing.
2. **Images:** `/image ...` or `Image Studio` mode routes to `/api/multimedia/generate-image`.
3. **Intent Detection:** Assigns one of the 5 specialised agents (`Research`, `Code`, `Business`, `Agriculture`, `Action`) unless manually pinned.
4. **Independent Review Delegation:**
   - `Smart` (default): Delegates a second-pass independent review for code, architecture, reasoning, and Action Agent tasks when daily chat quota has `>= 2` chats remaining.
   - `Always`: Delegates every eligible text prompt if quota permits.
   - `Off`: Single pass to conserve quota.
5. **Fallback Management:** Transient 502/503/504 or network timeouts retry once cleanly before reporting failure and recording the event in the local audit log.
6. **Single Answer Synthesis:** The user always receives one unified Puri AI answer with a collapsible trace pill showing agent, route, review status, fallback retry flag, verification checks, and latency.
