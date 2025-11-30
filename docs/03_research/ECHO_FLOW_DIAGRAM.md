# ECHO Request System - Visual Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                  🧠 ATLES-ECHO SYSTEM                           │
│                                                                  │
│  Always watching, always learning, always ready to help         │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐
│   YOU WORK   │  ← Your normal activities
└──────┬───────┘
       │
       ▼
┌─────────────────────────────────────────────┐
│     👁️  MONITORING LAYERS (Always On)       │
├─────────────────────────────────────────────┤
│  📺 Screen Monitor    → OCR text            │
│  ⌨️  Keystroke Monitor → Typed text          │
│  📋 Clipboard Monitor  → Copied text         │
│  🪟 App Monitor        → App switches        │
│  📁 File Watcher       → File changes        │
└──────────┬──────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────┐
│    🎯 EMBEDDING & STORAGE                   │
├─────────────────────────────────────────────┤
│  → ATLES Champion Embedding (768-dim)      │
│  → FAISS Vector DB (similarity search)     │
│  → SQLite Knowledge DB (metadata)          │
└──────────┬──────────────────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────┐
│    🔍 ECHO ANALYZER (Every 5 minutes)       │
├─────────────────────────────────────────────┤
│  1. Query recent activity (last hour)      │
│  2. Detect patterns:                       │
│     • Repeated topics                      │
│     • Long work sessions                   │
│     • Scattered focus                      │
│     • New research areas                   │
│     • Coding sessions                      │
│  3. Generate suggestion                    │
└──────────┬──────────────────────────────────┘
           │
           │ Pattern detected?
           │
           ▼
┌─────────────────────────────────────────────┐
│    💬 CREATE REQUEST                        │
├─────────────────────────────────────────────┤
│  {                                          │
│    id: "req_12345"                         │
│    type: "action"                          │
│    title: "Summarize Recent Work?"         │
│    description: "You've been working..."   │
│    reasoning: "Focused heavily on..."      │
│    action: "create_summary"                │
│  }                                          │
└──────────┬──────────────────────────────────┘
           │
           │ WebSocket Broadcast
           ▼
┌─────────────────────────────────────────────┐
│    🔔 NOTIFICATION APPEARS                  │
│    (Bottom-right of dashboard)              │
├─────────────────────────────────────────────┤
│  ┌───────────────────────────────────────┐ │
│  │ 💡 ECHO Suggestion                    │ │
│  │                                        │ │
│  │ Summarize Recent Work?                │ │
│  │                                        │ │
│  │ I've noticed you've been working on... │ │
│  │                                        │ │
│  │ [Show reasoning]                      │ │
│  │                                        │ │
│  │  [✓ Yes, do it]  [✗ No, thanks]      │ │
│  └───────────────────────────────────────┘ │
└──────────┬──────────────────────────────────┘
           │
           ▼
    ┌──────────────┐
    │  YOU DECIDE  │
    └──────┬───────┘
           │
      ┌────┴────┐
      ▼         ▼
   [YES]      [NO]
      │         │
      │         └─→ Request dismissed ✗
      │
      ▼
┌─────────────────────────────────────────────┐
│    ⚙️  ACTION EXECUTOR                       │
├─────────────────────────────────────────────┤
│  switch (action):                           │
│                                             │
│  create_summary:                            │
│    → Fetch related knowledge items          │
│    → Generate markdown summary              │
│    → Store as new knowledge                 │
│    → Return summary to you                  │
│                                             │
│  organize_research:                         │
│    → Group sources by similarity            │
│    → Create organized list                  │
│                                             │
│  create_code_summary:                       │
│    → List modified files                    │
│    → Extract key changes                    │
│    → Generate documentation                 │
│                                             │
│  remind_break:                              │
│    → Send reminder notification             │
│                                             │
└──────────┬──────────────────────────────────┘
           │
           │ Action complete!
           ▼
┌─────────────────────────────────────────────┐
│    ✅ RESULT BROADCAST                      │
├─────────────────────────────────────────────┤
│  WebSocket → Frontend                       │
│  Display success message                    │
│  Show result (summary, organized list, etc) │
└─────────────────────────────────────────────┘

═══════════════════════════════════════════════

    📊 PATTERN EXAMPLES

1️⃣  REPEATED TOPIC
    Screen captures: "Machine Learning basics" (x8)
    → Suggest: "Summarize ML learning?"

2️⃣  LONG SESSION
    45 events in 1 hour, no idle time
    → Suggest: "Take a 10-min break?"

3️⃣  SCATTERED FOCUS
    15 different apps/files in 30 minutes
    → Suggest: "Try focusing on one task?"

4️⃣  NEW RESEARCH
    12 web sources, 8 clipboard copies
    → Suggest: "Organize research sources?"

5️⃣  CODING SESSION
    24 .py files modified in 2 hours
    → Suggest: "Generate code documentation?"

═══════════════════════════════════════════════

    🎯 KEY FEATURES

✓ Non-intrusive    → Only suggests, never forces
✓ Privacy-first    → All data stays local
✓ Context-aware    → Uses your semantic knowledge
✓ Learns patterns  → Gets smarter over time
✓ Actionable       → Actually does helpful things
✓ Customizable     → Adjust check intervals, thresholds

═══════════════════════════════════════════════
```

