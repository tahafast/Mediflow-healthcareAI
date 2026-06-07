# MediFlow AI - Healthcare Document Assistant Backend

A production-ready FastAPI backend for analyzing and processing medical documents using AI. Built with a modular, service-oriented architecture designed for healthcare workflows and agent-based processing.

## ⚠️ Important Disclaimer

**This system is an educational tool and should NOT be used as a substitute for professional medical advice, diagnosis, or treatment.** Always consult with a licensed healthcare provider for medical decisions. MediFlow AI is for informational and educational purposes only.

## Project Purpose

MediFlow AI provides:
- Secure document upload and management
- Automated OCR and text extraction
- Medical entity extraction and analysis
- AI-powered plain-language explanations
- Comprehensive report generation
- Safety validation and compliance checks

Future versions will integrate advanced AI agents for more sophisticated medical analysis workflows.

## Folder Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── core/                      # Core configuration and utilities
│   │   ├── config.py              # Pydantic Settings configuration
│   │   ├── security.py            # Authentication and JWT handling
│   │   ├── logging.py             # Logging setup
│   │   └── __init__.py
│   ├── api/                       # API routers and endpoints
│   │   ├── v1/
│   │   │   ├── router.py          # Main v1 router
│   │   │   ├── endpoints/
│   │   │   │   ├── health.py      # Health check endpoints
│   │   │   │   ├── documents.py   # Document upload/management
│   │   │   │   ├── analysis.py    # Document analysis
│   │   │   │   ├── reports.py     # Report generation
│   │   │   │   └── __init__.py
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── models/                    # SQLAlchemy database models (optional)
│   ├── schemas/                   # Pydantic request/response models
│   │   ├── document.py
│   │   ├── analysis.py
│   │   ├── report.py
│   │   └── __init__.py
│   ├── services/                  # Business logic and external integrations
│   │   ├── document_service.py    # Document management
│   │   ├── ocr_service.py         # Text extraction (OCR)
│   │   ├── analysis_service.py    # Medical analysis logic
│   │   ├── llm_service.py         # LLM provider abstraction
│   │   ├── safety_service.py      # Safety and compliance checks
│   │   ├── report_service.py      # Report generation
│   │   └── __init__.py
│   ├── agents/                    # AI agents for complex workflows
│   │   ├── graph.py               # LangGraph orchestration
│   │   ├── document_agent.py      # Document processing agent
│   │   ├── medical_extraction_agent.py  # Medical NER
│   │   ├── explanation_agent.py   # Explanation generation
│   │   ├── safety_agent.py        # Safety validation
│   │   └── __init__.py
│   ├── db/                        # Database configuration
│   │   ├── base.py                # SQLAlchemy setup
│   │   ├── session.py             # Session management
│   │   └── __init__.py
│   ├── utils/                     # Utility functions
│   │   ├── file_utils.py          # File upload helpers
│   │   ├── validators.py          # Input validation
│   │   ├── response.py            # Response formatting
│   │   └── __init__.py
│   └── tests/                     # Test suite
│       ├── test_health.py
│       ├── test_documents.py
│       └── __init__.py
├── uploads/                       # Uploaded documents directory
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
├── Dockerfile                     # Docker configuration
└── README.md                      # This file
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- pip or conda
- Optional: Ollama (for local LLM) or API keys for Gemini/OpenAI
- Optional: Tesseract OCR

### 1. Clone and Navigate

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

**Key configurations:**
- `LLM_PROVIDER`: Set to `ollama`, `gemini`, or `openai`
- `OLLAMA_BASE_URL`: Local Ollama instance (default: http://localhost:11434)
- `MAX_FILE_SIZE_MB`: Maximum upload size (default: 50 MB)
- `UPLOAD_DIR`: Where to store uploaded files

### 5. Create Uploads Directory

```bash
mkdir -p uploads
```

### 6. Run Server

```bash
uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET /api/v1/health
GET /api/v1/ready
```

### Document Management

**Upload Document**
```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data

file: <PDF, PNG, JPG, or JPEG>
```

Response:
```json
{
  "document_id": "uuid",
  "filename": "lab_results.pdf",
  "content_type": "application/pdf",
  "size_mb": 0.5,
  "status": "uploaded",
  "uploaded_at": "2024-01-15T10:30:00Z"
}
```

**Get Document**
```bash
GET /api/v1/documents/{document_id}
```

**List Documents**
```bash
GET /api/v1/documents
```

### Analysis

**Analyze Document**
```bash
POST /api/v1/analysis/{document_id}
```

Response:
```json
{
  "analysis_id": "uuid",
  "document_id": "uuid",
  "extracted_text": "...",
  "medical_entities": [
    {
      "entity": "Hemoglobin",
      "value": "14.2 g/dL",
      "confidence": 0.92
    }
  ],
  "abnormal_flags": [
    {
      "flag": "Mild elevation",
      "severity": "low",
      "recommendation": "Monitor closely"
    }
  ],
  "explanation": "...",
  "safety_notice": "⚠️ Educational tool only...",
  "created_at": "2024-01-15T10:35:00Z"
}
```

**Get Analysis**
```bash
GET /api/v1/analysis/{analysis_id}
```

### Reports

**Generate Report**
```bash
POST /api/v1/reports/{analysis_id}
```

**Get Report**
```bash
GET /api/v1/reports/{report_id}
```

**List Reports by Analysis**
```bash
GET /api/v1/reports/analysis/{analysis_id}
```

## Running Tests

```bash
pytest app/tests/ -v
pytest app/tests/ --cov=app  # With coverage
```

## Architecture Highlights

### Service-Oriented Design
- **API endpoints** → **Service layer** → **Utilities & External services**
- No business logic in endpoints
- Easy to test and maintain

### Modular Services
- `DocumentService`: File management
- `OCRService`: Text extraction
- `AnalysisService`: Medical analysis
- `LLMService`: LLM abstraction (Ollama/Gemini/OpenAI)
- `SafetyService`: Compliance and safety checks
- `ReportService`: Report generation

### Agent Framework (Extensible)
Placeholder agents for future LangGraph integration:
- `DocumentAgent`: Pre-processing
- `MedicalExtractionAgent`: NER
- `ExplanationAgent`: NLG
- `SafetyAgent`: Validation

### Error Handling
- HTTPException for API errors (400, 404, 500)
- Validation for file types and sizes
- Structured logging throughout

### Security
- CORS configured
- JWT token support (ready to implement)
- File type validation
- Safety disclaimers

## Configuration

All configuration via environment variables in `.env`:

```
# Application
APP_NAME=MediFlow AI
DEBUG=True

# Server
HOST=0.0.0.0
PORT=8000

# Files
UPLOAD_DIR=uploads
MAX_FILE_SIZE_MB=50

# LLM (choose one)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
```

## Docker Deployment

```bash
docker build -t mediflow-ai .
docker run -p 8000:8000 -v $(pwd)/uploads:/app/uploads mediflow-ai
```

## Logging

Logs output to console with format:
```
2024-01-15 10:30:45 - mediflow.services.document - INFO - Document uploaded successfully: uuid
```

Adjust `LOG_LEVEL` in `.env` (DEBUG, INFO, WARNING, ERROR).

## Next Implementation Steps

1. **Database Integration**
   - Replace in-memory stores with SQLAlchemy ORM
   - Implement PostgreSQL/MySQL support
   - Add database migrations with Alembic

2. **LLM Integration**
   - Connect to Ollama for local inference
   - Integrate Google Gemini API
   - Add prompt templates and chains

3. **Advanced OCR**
   - Integrate Tesseract for image documents
   - Add support for handwritten notes
   - Implement table detection

4. **Medical Entity Recognition**
   - Integrate spaCy for NER
   - Train domain-specific models
   - Add ICD-10 code mapping

5. **Authentication & Authorization**
   - Implement JWT auth
   - Add role-based access control
   - Support for multi-tenant deployments

6. **LangGraph Agents**
   - Implement full workflow graph
   - Add agent state management
   - Integrate tool calling

7. **Enhanced Safety**
   - Content moderation APIs
   - Medical knowledge base validation
   - Audit logging for compliance

8. **Monitoring & Observability**
   - Add Prometheus metrics
   - Implement OpenTelemetry tracing
   - Create Grafana dashboards

9. **API Documentation**
   - Swagger UI (auto-generated at `/docs`)
   - ReDoc at `/redoc`
   - OpenAPI schema export

10. **Performance**
    - Add request/response caching
    - Implement async queue processing
    - Database connection pooling

## Development Commands

```bash
# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/

# Tests
pytest app/tests/ -v --cov=app

# Run with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Generate requirements lock
pip freeze > requirements.txt
```

## API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI

## Support & Feedback

- Report issues with detailed logs from `./logs/`
- Include API request/response examples
- Specify LLM provider and version

## License

Educational project. Not for production medical use.

---

**Last Updated**: January 2024  
**Version**: 0.1.0
