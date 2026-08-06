                                      USER
                                        │
                                        ▼
                             Web / Mobile UI
                                        │
                                        ▼
                              FastAPI Gateway
                                        │
                                        ▼
                           Authentication (JWT/OAuth)
                                        │
                                        ▼
                          AI Request Orchestrator
                                        │
              ┌─────────────────────────┼─────────────────────────┐
              │                         │                         │
              ▼                         ▼                         ▼
      Intent Classifier         Permission Engine          Context Manager
              │                         │                         │
              └───────────────┬─────────┴───────────────┬─────────┘
                              ▼
                    Knowledge Source Router
                              │
 ┌──────────────┬──────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
 ▼              ▼              ▼              ▼              ▼              ▼
Documents    Repository     SQL DB       Google Drive     Conversation    Internet
(PDF/DOC)      (Qdrant)     Connectors      Connector        History       Search
 │              │              │              │              │              │
 ▼              ▼              ▼              ▼              ▼              ▼
Retriever    Retriever     SQL Agent     Drive Agent      Memory         Web Search
 └──────────────┴──────────────┴──────────────┴──────────────┴──────────────┘
                              │
                              ▼
                      Context Aggregator
                              │
                              ▼
                         Prompt Builder
                              │
                              ▼
                    LLM (OpenAI / Claude / etc.)
                              │
                              ▼
                    Response + Sources + Actions
                              │
                              ▼
                         Save Conversation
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



