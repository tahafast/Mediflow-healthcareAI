# MediFlow AI - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                         │
│                         app/main.py                              │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                    ┌───────────┴──────────┐
                    │                      │
          ┌─────────▼────────────┐  ┌─────▼──────────────┐
          │   API Router v1      │  │  Middleware        │
          │  app/api/v1/router.py│  │  - CORS            │
          └─────────┬────────────┘  │  - Logging         │
                    │               └────────────────────┘
      ┌─────────────┼─────────────┬─────────────┐
      │             │             │             │
  ┌───▼─┐   ┌──────▼──┐   ┌─────▼──┐   ┌──────▼──┐
  │Health│   │Documents│   │Analysis│   │Reports  │
  │      │   │         │   │        │   │         │
  └───┬──┘   └────┬────┘   └────┬───┘   └────┬────┘
      │           │             │            │
      └───────────┼─────────────┼────────────┘
                  │             │
        ┌─────────▼─────────┐   │
        │  Services Layer   │   │
        │                   │   │
        │ ┌───────────────┐ │   │
        │ │ Document      │ │   │
        │ │ Service       │ │   │
        │ └───────┬───────┘ │   │
        │         │         │   │
        │ ┌───────▼────────┐│   │
        │ │ OCR Service    ││   │
        │ └────────┬───────┘│   │
        │          │        │   │
        │ ┌────────▼──────┐ │   │
        │ │ Analysis      │ │   │
        │ │ Service       │ │   │
        │ └────────┬──────┘ │   │
        │          │        │   │
        │ ┌────────▼──────┐ │   │
        │ │ LLM Service   │ │   │
        │ └────────┬──────┘ │   │
        │          │        │   │
        │ ┌────────▼──────┐ │   │
        │ │ Safety        │ │   │
        │ │ Service       │ │   │
        │ └───────────────┘ │   │
        │                   │   │
        │ ┌───────────────┐ │   │
        │ │ Report        │ │   │
        │ │ Service       │ │   │
        │ └───────────────┘ │   │
        └───────────────────┘   │
                                │
                    ┌───────────▼──────────┐
                    │  Agents Layer        │
                    │                      │
                    │ ┌──────────────────┐ │
                    │ │ Document Agent   │ │
                    │ └──────────────────┘ │
                    │                      │
                    │ ┌──────────────────┐ │
                    │ │ Medical Extract  │ │
                    │ │ Agent            │ │
                    │ └──────────────────┘ │
                    │                      │
                    │ ┌──────────────────┐ │
                    │ │ Explanation      │ │
                    │ │ Agent            │ │
                    │ └──────────────────┘ │
                    │                      │
                    │ ┌──────────────────┐ │
                    │ │ Safety Agent     │ │
                    │ └──────────────────┘ │
                    └──────────────────────┘
                                │
                    ┌───────────▼──────────┐
                    │  Data Models         │
                    │                      │
                    │ - Pydantic Schemas   │
                    │ - SQLAlchemy Models  │
                    │ - In-memory Stores   │
                    └──────────────────────┘
                                │
                    ┌───────────▼──────────┐
                    │  External Services   │
                    │                      │
                    │ - Ollama LLM         │
                    │ - Tesseract OCR      │
                    │ - Database (future)  │
                    └──────────────────────┘
```

## Data Flow

### Upload → Analysis → Report Flow

```
1. CLIENT
   └─ POST /api/v1/documents/upload
      │
      └─ DocumentEndpoint.upload_document()
         │
         └─ DocumentService.upload_document()
            │
            ├─ Validate file type & size
            ├─ Save file to uploads/
            └─ Store metadata in DOCUMENTS_DB
               │
               └─ Return DocumentUploadResponse

2. CLIENT
   └─ POST /api/v1/analysis/{document_id}
      │
      └─ AnalysisEndpoint.analyze_document()
         │
         └─ AnalysisService.analyze_document()
            │
            ├─ Get document from DocumentService
            │
            ├─ OCRService.extract_text()
            │  └─ Placeholder or Tesseract
            │
            ├─ AnalysisService._extract_medical_entities()
            │  └─ Placeholder or NER model
            │
            ├─ AnalysisService._identify_abnormal_flags()
            │  └─ Placeholder or LLM
            │
            ├─ AnalysisService._generate_explanation()
            │  └─ LLMService.call_llm()
            │
            └─ SafetyService.validate_analysis()
               │
               └─ Return AnalysisResponse

3. CLIENT
   └─ POST /api/v1/reports/{analysis_id}
      │
      └─ ReportEndpoint.generate_report()
         │
         └─ ReportService.generate_report()
            │
            ├─ Get analysis from AnalysisService
            │
            ├─ Format medical findings
            ├─ Generate clinical notes
            ├─ Generate recommendations
            │
            └─ Return ReportResponse
```

## Module Responsibilities

### Core (app/core/)
- **config.py**: Pydantic Settings for all configuration
- **logging.py**: Centralized logging setup
- **security.py**: JWT token generation and validation

### API (app/api/v1/)
- **endpoints/health.py**: Health check endpoints
- **endpoints/documents.py**: Document upload/retrieval
- **endpoints/analysis.py**: Document analysis
- **endpoints/reports.py**: Report generation
- **router.py**: Combines all endpoints into v1 router

### Services (app/services/)
- **document_service.py**: Document lifecycle management
- **ocr_service.py**: Text extraction from documents
- **llm_service.py**: LLM provider abstraction (Ollama, Gemini, OpenAI)
- **analysis_service.py**: Medical analysis orchestration
- **safety_service.py**: Safety checks and compliance
- **report_service.py**: Report generation

### Agents (app/agents/)
- **graph.py**: LangGraph orchestration (placeholder)
- **document_agent.py**: Document preprocessing
- **medical_extraction_agent.py**: Medical entity extraction
- **explanation_agent.py**: Natural language generation
- **safety_agent.py**: Safety validation

### Schemas (app/schemas/)
- **document.py**: Document request/response models
- **analysis.py**: Analysis request/response models
- **report.py**: Report request/response models

### Utils (app/utils/)
- **file_utils.py**: File upload utilities
- **validators.py**: Input validation
- **response.py**: Response formatting

## Key Design Patterns

### 1. Service Layer Pattern
```
Endpoint → Service → Utilities/External Services
```
Endpoints only handle HTTP concerns, services handle business logic.

### 2. Dependency Injection
Configuration and logging are injected via getter functions:
```python
settings = get_settings()  # Cached Pydantic Settings
logger = get_logger("module.name")  # Module-specific logger
```

### 3. Schema Validation
Pydantic handles all request/response validation:
```python
class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    # ... automatic validation
```

### 4. In-Memory Stores
Currently using simple dicts for prototyping:
```python
DOCUMENTS_DB = {}  # Replace with SQLAlchemy in production
```

## Integration Points

### LLM Integration
Currently configurable via `LLM_PROVIDER` setting:
- **ollama**: Local inference (default)
- **gemini**: Google Gemini API
- **openai**: OpenAI API

### OCR Integration
Placeholder implementations in `OCRService`:
- PDF: PyPDF2 (placeholder)
- Images: Tesseract (placeholder)

### Database Integration
Ready for SQLAlchemy:
```python
from app.db.base import Base, SessionLocal, engine
```

## Future Enhancements

### 1. Database
Replace in-memory stores with PostgreSQL/MySQL:
```python
from sqlalchemy import Column, String, DateTime
from app.db.base import Base

class Document(Base):
    __tablename__ = "documents"
    document_id = Column(String, primary_key=True)
    filename = Column(String)
    # ...
```

### 2. LangGraph Agents
Implement full workflow graph:
```python
from langgraph.graph import StateGraph

graph = StateGraph(AnalysisState)
graph.add_node("extract", extraction_node)
graph.add_node("explain", explanation_node)
graph.add_edge("extract", "explain")
```

### 3. Authentication
Enable JWT security:
```python
from fastapi import Depends, Security

@router.post("/documents/upload")
async def upload(
    file: UploadFile,
    current_user = Depends(get_current_user)
):
    # ...
```

### 4. Async Task Processing
Add Celery for long-running tasks:
```python
@app.post("/api/v1/analysis/{document_id}")
async def analyze(document_id: str):
    task = analyze_task.delay(document_id)
    return {"task_id": task.id}
```

## Configuration Hierarchy

1. **Defaults**: Hardcoded in `config.py`
2. **Environment**: Loaded from `.env` file
3. **Runtime**: Can be overridden via environment variables

```python
# These are equivalent:
export LLM_PROVIDER=ollama
LLM_PROVIDER=ollama python app.main

# Or via .env
echo "LLM_PROVIDER=ollama" > .env
```

## Error Handling Strategy

### Validation Errors
```python
raise HTTPException(
    status_code=400,
    detail="File type not allowed"
)
```

### Not Found Errors
```python
raise HTTPException(
    status_code=404,
    detail="Document not found"
)
```

### Server Errors
```python
raise HTTPException(
    status_code=500,
    detail="Analysis failed"
)
```

---

This architecture is designed to be:
- **Modular**: Each component has single responsibility
- **Testable**: Services can be tested independently
- **Extensible**: Easy to add new endpoints, services, agents
- **Production-ready**: Proper error handling, logging, configuration
- **Healthcare-focused**: Safety checks and compliance built-in
