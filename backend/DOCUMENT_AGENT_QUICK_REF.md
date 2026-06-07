# DocumentAgent Quick Reference

## Quick Start

```python
from app.agents.document.agent import DocumentAgent

# 1. Create agent
agent = DocumentAgent()

# 2. Analyze document
analysis = await agent.analyze("doc-id", raw_text)

# 3. Access results
print(analysis.document_type)           # e.g., "CBC Report"
print(analysis.medical_specialties)     # [MedicalSpecialty(...)]
print(analysis.test_categories)         # [TestCategory(...)]
print(analysis.sections)                # [DocumentSection(...)]
print(analysis.summary)                 # AI summary
print(analysis.confidence)              # 0.93
```

## Architecture at a Glance

```
Raw Text → Preprocessing (Fast) → LLM Understanding (Smart) → Structured Output

Layer 1: Deterministic
- OCR noise removal
- Text normalization
- Structure detection
- Metadata extraction

Layer 2: LLM-Powered
- Document classification
- Section detection
- Specialty identification
- Test category detection
```

## Provider Configuration

### Environment Variables (.env)
```
LLM_PROVIDER=ollama              # Choose: ollama, gemini, openai, claude
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
```

### Programmatic
```python
# Option 1: Use configured provider
agent = DocumentAgent()

# Option 2: Specify provider
from app.agents.document.llm.base import OllamaProvider
provider = OllamaProvider(base_url="...", model="mistral")
agent = DocumentAgent(llm_provider=provider)

# Option 3: Config object
from app.agents.document.agent import DocumentAgentConfig
config = DocumentAgentConfig(llm_provider_name="ollama")
agent = config.create_agent()
```

## Key Components

### DocumentAgent
Main orchestrator. No business logic, just coordinates layers.

```python
agent = DocumentAgent(llm_provider=None, aggressive_cleaning=False)
analysis = await agent.analyze(document_id, raw_text)
validation = await agent.validate_document(document_id, raw_text)
```

### Layer 1: DocumentPreprocessor
Deterministic preprocessing without semantic understanding.

```python
preprocessor = DocumentPreprocessor(aggressive_cleaning=False)
preprocessed = await preprocessor.preprocess(doc_id, raw_text)

# Access:
preprocessed.cleaned_text            # Cleaned text
preprocessed.structure               # Detected headers, tables, etc.
preprocessed.metadata                # Extracted patient info
preprocessed.detected_sections_hints # Hints for LLM
preprocessed.text_stats              # Character counts, etc.
preprocessed.processing_warnings     # Any issues
```

### Layer 2: LLM Providers
Intelligent understanding using language models.

```python
from app.agents.document.llm.base import BaseLLMProvider, OllamaProvider

# All providers implement this interface
provider: BaseLLMProvider = OllamaProvider()

# Methods:
classification = await provider.classify_document(text, metadata, hints)
sections = await provider.extract_sections(text, hints, doc_type)
validation = await provider.validate_structure(text)
```

### LLMProviderFactory
Create providers from configuration.

```python
from app.agents.document.llm.factory import LLMProviderFactory

# From config
provider = LLMProviderFactory.create_provider()

# Specific provider
provider = LLMProviderFactory.create_provider("ollama")

# List available
LLMProviderFactory.get_available_providers()  # ['ollama', 'gemini', ...]

# Register custom
class CustomProvider(BaseLLMProvider):
    ...
LLMProviderFactory.register_provider("custom", CustomProvider)
```

## Output Models

### DocumentAnalysis (Main Output)
```python
DocumentAnalysis(
    document_id: str                    # Unique ID
    document_type: str                  # "CBC Report", etc.
    medical_specialties: List[MedicalSpecialty]
    test_categories: List[TestCategory]
    sections: List[DocumentSection]
    summary: str                        # AI-generated
    confidence: float                   # 0.0-1.0
    metadata: DocumentMetadata
    raw_text_length: int
    cleaned_text_length: int
    processing_notes: List[str]
    analysis_timestamp: datetime
)
```

### Supporting Models
```python
MedicalSpecialty(
    specialty: str              # "Hematology", "Cardiology", etc.
    confidence: float           # 0.0-1.0
    evidence: List[str]         # Why detected: ["RBC", "WBC", ...]
)

TestCategory(
    category: str               # "Complete Blood Count", etc.
    tests: List[str]            # Individual tests: ["RBC", "WBC", ...]
    confidence: float           # 0.0-1.0
)

DocumentSection(
    name: str                   # Section name
    content: str                # Section content
    start_position: int         # Position in original text
    confidence: float           # 0.0-1.0
    type: str                   # "header", "body", "table", etc.
)

DocumentMetadata(
    patient_name: str
    patient_id: str
    report_date: datetime
    facility: str
    provider_name: str
    ...
)
```

## Examples

### Basic Analysis
```python
agent = DocumentAgent()

analysis = await agent.analyze(
    document_id="lab-001",
    raw_text="Patient Report...\nTest Results..."
)

print(f"Type: {analysis.document_type}")
print(f"Confidence: {analysis.confidence:.1%}")
```

### Custom LLM Provider
```python
from app.agents.document.llm.base import OllamaProvider

ollama = OllamaProvider(
    base_url="http://localhost:11434",
    model="neural-chat"
)

agent = DocumentAgent(llm_provider=ollama)
analysis = await agent.analyze("doc-1", text)
```

### Validation Before Analysis
```python
validation = await agent.validate_document("doc-1", raw_text)

if validation["is_valid"]:
    analysis = await agent.analyze("doc-1", raw_text)
else:
    print("Document issues:", validation["warnings"])
```

### Batch Processing
```python
documents = [
    ("doc-1", text1),
    ("doc-2", text2),
    ("doc-3", text3),
]

agent = DocumentAgent()

# Process in parallel
tasks = [agent.analyze(doc_id, text) for doc_id, text in documents]
results = await asyncio.gather(*tasks)

for result in results:
    print(f"{result.document_type}: {result.confidence:.1%}")
```

## Common Tasks

### Get document type and confidence
```python
print(f"{analysis.document_type}: {analysis.confidence:.1%}")
```

### Get all detected specialties
```python
for spec in analysis.medical_specialties:
    print(f"{spec.specialty} ({spec.confidence:.1%})")
```

### Get all sections
```python
for section in analysis.sections:
    print(f"- {section.name} (confidence: {section.confidence:.1%})")
```

### Access patient metadata
```python
meta = analysis.metadata
print(f"Patient: {meta.patient_name} ({meta.patient_id})")
print(f"Facility: {meta.facility}")
```

### Check for processing issues
```python
if analysis.processing_notes:
    for note in analysis.processing_notes:
        print(f"⚠️  {note}")
```

## Testing

### With Mock Provider
```python
from app.agents.document.llm.base import BaseLLMProvider, LLMClassificationResult

class MockProvider(BaseLLMProvider):
    async def classify_document(self, ...):
        return LLMClassificationResult(
            document_type="CBC Report",
            medical_specialties=[{"specialty": "Hematology", "confidence": 1.0}],
            test_categories=[{"category": "CBC", "tests": ["RBC"], "confidence": 1.0}],
            probable_sections=[{"name": "Results", "confidence": 1.0}],
            summary="Mock summary",
            confidence=1.0,
            reasoning="Mock"
        )
    
    async def extract_sections(self, ...):
        return [{"name": "Results", "content": "...", "confidence": 1.0}]
    
    async def validate_structure(self, ...):
        return {"valid": True}

# Use in tests
mock = MockProvider()
agent = DocumentAgent(llm_provider=mock)
analysis = await agent.analyze("test-doc", "test text")
assert analysis.document_type == "CBC Report"
```

## Performance Tips

1. **Use appropriate LLM model**
   - Faster: Ollama (local), Mistral, Llama2
   - More powerful: OpenAI, Claude, Gemini

2. **Batch processing**
   ```python
   # Process multiple docs concurrently
   results = await asyncio.gather(
       agent.analyze("doc1", text1),
       agent.analyze("doc2", text2),
       agent.analyze("doc3", text3),
   )
   ```

3. **Validate before analysis**
   - Check document quality first
   - Skip obviously invalid documents

4. **Cache results**
   - Documents don't change
   - Store analysis results

## Troubleshooting

### LLM not responding
- Check LLM provider is running
- For Ollama: `http://localhost:11434/api/tags`
- Verify API keys for cloud providers
- Check network connectivity

### Poor classification confidence
- Ensure sufficient text (~200+ chars)
- Check for OCR errors
- Try different LLM model
- Increase token limits

### Section detection missing
- May be too short or irregular format
- Check preprocessing warnings
- Validate document structure
- Try less aggressive cleaning

### Processing warnings
- Document may have OCR errors
- May need manual review
- Use different OCR tool
- Check source file quality

## Integration Points

### Next Step: MedicalExtractionAgent
```python
# DocumentAgent produces sections
analysis = await document_agent.analyze("doc-1", text)

# Pass to extraction
for section in analysis.sections:
    entities = await extraction_agent.extract(section)
```

### Next Step: ExplanationAgent
```python
# DocumentAgent produces summary
analysis = await document_agent.analyze("doc-1", text)

# Generate explanation
explanation = await explanation_agent.generate(
    summary=analysis.summary,
    specialties=analysis.medical_specialties
)
```

### Next Step: SafetyAgent
```python
# Validate document analysis
validated = await safety_agent.validate(analysis)
```

---

**Last Updated:** January 2024  
**Status:** Production Ready  
**Versioning:** Semantic versioning per provider implementation
