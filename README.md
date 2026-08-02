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