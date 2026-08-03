                                           USER
                                             │
                                             ▼
                                   Chat Input Box
                                             │
                                             ▼
                                Input Classification Layer
                                             │
         ┌───────────────────────────────────┼───────────────────────────────────┐
         │                                   │                                   │
         ▼                                   ▼                                   ▼
   Repository URL                     Document Upload                    Normal Question
 (GitHub/GitLab/etc.)              (PDF/DOCX/PPT/TXT)                 (General Chat)
         │                                   │                                   │
         ▼                                   ▼                                   ▼
 Repository Module                  Document Module                     Chat Module
         │                                   │                                   │
         ▼                                   ▼                                   ▼
 Connector Factory                  Document Upload API                 AI Mode Service
         │                                   │                                   │
         ▼                                   ▼                                   ▼
 Clone Repository                   Extract Text                  Determine Search Strategy
         │                                   │                                   │
         ▼                                   ▼                    ┌──────────────┴───────────────┐
 Scan Repository                    Clean Text                    │                              │
         │                           │                             ▼                              ▼
         ▼                           ▼                    Document Search                 Web Search
 Parse Source Code                 Chunk Builder                 │                              │
         │                           │                           ▼                              ▼
         ▼                           ▼                    Qdrant Search                  Search Engine
 Code Analysis                 Document Chunks                │                              │
         │                           │                         └──────────────┬───────────────┘
         ▼                           ▼                                        ▼
 Repository Chunks              Generate Embeddings                    Build Context
         │                           │                                        │
         ▼                           ▼                                        ▼
 Generate Embeddings          Store in Qdrant                          LLM Response
         │                           │                                        │
         ▼                           ▼                                        ▼
 Store in Qdrant              Document Metadata                    Stream Answer
         │
         ▼
 Repository Dashboard


                            USER
                              │
                              ▼
                     Single Chat Interface
                              │
                              ▼
                     Input Classification
                              │
     ┌────────────────────────┼────────────────────────┐
     │                        │                        │
     ▼                        ▼                        ▼
 Repository URL          Document Upload         General Question
     │                        │                        │
     ▼                        ▼                        ▼
 Repository Service     Document Service        Chat Service
     │                        │                        │
     ▼                        ▼                        ▼
 Repository Index       Document Index           AI Mode
     │                        │                        │
     └──────────────┬─────────┴───────────────┐
                    │                         │
                    ▼                         ▼
             Qdrant Vector DB           Web Search
                    │                         │
                    └──────────┬──────────────┘
                               ▼
                        Prompt Builder
                               │
                               ▼
                              LLM
                               │
                               ▼
                       Streaming Response



                     User
                       │
                AI Workspace
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
   Knowledge      Repository      Live Sources
      Hub             Hub              Hub
        │              │              │
        ├──── Documents ──────┐       │
        ├──── Images ─────────┤       │
        ├──── Excel ──────────┤       │
        ├──── Audio ──────────┤       │
        ├──── Video ──────────┤       │
        ├──── Database ───────┤       │
        ├──── Websites ───────┤       │
        ├──── Git Repos ──────┤       │
        └──── Cloud Drives ───┘       │
                     │
               Vector Database
                 (Qdrant)
                     │
             Retrieval Engine
                     │
             Multi-Agent AI
                     │
              Final AI Answer



Phase 1 — Backend (100%)
✅ Repository creation
✅ Repository processing
⬜ Conversation ↔ Repository mapping
⬜ Repository persistence in history
⬜ Repository-aware chat
⬜ Repository search improvements
⬜ Dashboard API improvements
⬜ API extraction
⬜ Dependency extraction
⬜ Framework detection
⬜ Architecture generation
Phase 2 — Frontend (100%)
✅ Repository card
✅ Progress polling
⬜ History restoration
⬜ Modern dashboard popup
⬜ Visual architecture diagram
⬜ Repository quick actions
⬜ Repository search UI
⬜ Loading animations
⬜ Error handling
⬜ Empty states
Phase 3 — AI Integration
⬜ Repository memory
⬜ Repository RAG
⬜ REST API detection
⬜ Database explanation
⬜ Authentication flow
⬜ Sequence diagrams
⬜ Class diagrams
⬜ Dependency graph
Then we'll move to the remaining modules

After Repository is finished, we'll complete:

Documents
Google Drive
AI Chat
Reports
Dashboard Analytics
Voice
Authentication
Settings
Profile
History
AI Mode
Enterprise Admin
Production deployment
Performance optimization
Testing



