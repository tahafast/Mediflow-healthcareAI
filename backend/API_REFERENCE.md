# MediFlow AI - API Quick Reference

## Base URL
```
http://localhost:8000
```

## Endpoints

### Health & Status
- `GET /api/v1/health` - Health check
- `GET /api/v1/ready` - Readiness check

### Documents
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List all documents
- `GET /api/v1/documents/{document_id}` - Get document details

### Analysis
- `POST /api/v1/analysis/{document_id}` - Analyze a document
- `GET /api/v1/analysis/{analysis_id}` - Get analysis results

### Reports
- `POST /api/v1/reports/{analysis_id}` - Generate report
- `GET /api/v1/reports/{report_id}` - Get report details
- `GET /api/v1/reports/analysis/{analysis_id}` - List reports for analysis

## Example Workflow

### 1. Upload Document
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@lab_results.pdf"
```

Response:
```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "lab_results.pdf",
  "content_type": "application/pdf",
  "size_mb": 0.5,
  "status": "uploaded",
  "uploaded_at": "2024-01-15T10:30:00Z"
}
```

### 2. Analyze Document
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/550e8400-e29b-41d4-a716-446655440000"
```

Response:
```json
{
  "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "extracted_text": "Lab Results: Hemoglobin 14.2 g/dL, WBC 7.5 K/uL...",
  "medical_entities": [
    {
      "entity": "Hemoglobin",
      "value": "14.2 g/dL",
      "confidence": 0.92
    }
  ],
  "abnormal_flags": [],
  "explanation": "The lab results indicate normal blood counts...",
  "safety_notice": "⚠️ This is an educational tool...",
  "created_at": "2024-01-15T10:35:00Z"
}
```

### 3. Generate Report
```bash
curl -X POST "http://localhost:8000/api/v1/reports/660e8400-e29b-41d4-a716-446655440000"
```

Response:
```json
{
  "report_id": "770e8400-e29b-41d4-a716-446655440000",
  "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "summary": "Analysis of document...",
  "medical_findings": "- Hemoglobin: 14.2 g/dL (confidence: 92%)\n...",
  "clinical_notes": "No abnormal findings detected.",
  "recommendations": "- Continue routine follow-up...",
  "created_at": "2024-01-15T10:40:00Z"
}
```

## Supported File Types
- PDF (.pdf)
- PNG (.png)
- JPEG (.jpg, .jpeg)

## Error Codes
- `400 Bad Request` - Invalid file type or missing parameters
- `404 Not Found` - Document/analysis/report not found
- `413 Payload Too Large` - File exceeds 50 MB limit
- `500 Internal Server Error` - Server error

## Interactive Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
