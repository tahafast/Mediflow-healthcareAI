"""Integration examples for the new DocumentAgent."""
import asyncio
from app.agents.document.agent import DocumentAgent, DocumentAgentConfig
from app.agents.document.llm.factory import LLMProviderFactory
from app.agents.document.llm.base import OllamaProvider


async def example_1_basic_usage():
    """Basic usage with default configuration."""
    print("=== Example 1: Basic Usage ===\n")

    # Create agent with default LLM provider from config
    agent = DocumentAgent()

    # Analyze a document
    document_id = "doc-001"
    raw_text = """
    PATIENT REPORT
    Name: John Doe
    Date: 2024-01-15

    COMPLETE BLOOD COUNT
    Hemoglobin: 14.2 g/dL
    WBC: 7.5 K/uL
    Platelets: 250 K/uL

    FINDINGS:
    All values within normal range.
    """

    analysis = await agent.analyze(document_id, raw_text)

    print(f"Document Type: {analysis.document_type}")
    print(f"Confidence: {analysis.confidence:.2%}")
    print(f"Specialties: {[s.specialty for s in analysis.medical_specialties]}")
    print(f"Test Categories: {[t.category for t in analysis.test_categories]}")
    print(f"Sections: {[s.name for s in analysis.sections]}")


async def example_2_custom_llm_provider():
    """Use specific LLM provider."""
    print("\n=== Example 2: Custom LLM Provider ===\n")

    # Create agent with specific Ollama configuration
    ollama = OllamaProvider(
        base_url="http://localhost:11434",
        model="mistral"
    )
    agent = DocumentAgent(llm_provider=ollama)

    document_id = "doc-002"
    raw_text = """
    DISCHARGE SUMMARY
    Patient: Jane Smith
    Admission: 2024-01-10
    Discharge: 2024-01-15

    DIAGNOSIS:
    - Pneumonia
    - Type 2 Diabetes

    TREATMENT:
    - Antibiotics prescribed
    - Glucose monitoring
    """

    analysis = await agent.analyze(document_id, raw_text)
    print(f"Document analyzed: {analysis.document_type}")


async def example_3_validation():
    """Validate document quality before analysis."""
    print("\n=== Example 3: Document Validation ===\n")

    agent = DocumentAgent()

    document_id = "doc-003"
    raw_text = """INVALID###DOCUMENT%%%With lots of%%%OCR noise!!!"""

    # Validate document
    validation = await agent.validate_document(document_id, raw_text)

    print(f"Is Valid: {validation['is_valid']}")
    print(f"Warnings: {validation['warnings']}")
    print(f"Text Stats: {validation['text_stats']}")


async def example_4_configuration_approach():
    """Using configuration object for reproducibility."""
    print("\n=== Example 4: Configuration-Based Approach ===\n")

    # Define configuration
    config = DocumentAgentConfig(
        llm_provider_name="ollama",
        aggressive_cleaning=True,
        max_text_length=100000,
    )

    # Create agent from config
    agent = config.create_agent()

    document_id = "doc-004"
    raw_text = """
    LAB REPORT
    Test: Lipid Panel

    Results:
    Total Cholesterol: 180 mg/dL
    HDL: 50 mg/dL
    LDL: 110 mg/dL
    Triglycerides: 100 mg/dL
    """

    analysis = await agent.analyze(document_id, raw_text)
    print(f"Analysis complete: {analysis.document_type}")


async def example_5_provider_swapping():
    """Demonstrate easy provider swapping."""
    print("\n=== Example 5: Provider Swapping ===\n")

    # List available providers
    available = LLMProviderFactory.get_available_providers()
    print(f"Available providers: {available}")

    # Create agent with one provider
    print("\nUsing Ollama...")
    agent_ollama = DocumentAgent(
        llm_provider=OllamaProvider()
    )

    # Later, swap to another provider (once implemented)
    print("Can easily swap to Gemini, OpenAI, or Claude")
    print("Just pass different provider to DocumentAgent")


async def example_6_batch_processing():
    """Process multiple documents efficiently."""
    print("\n=== Example 6: Batch Processing ===\n")

    agent = DocumentAgent()

    documents = [
        {
            "id": "doc-005",
            "text": "CBC Report\nHemoglobin: 14.0"
        },
        {
            "id": "doc-006",
            "text": "LFT Report\nAST: 35 U/L"
        },
        {
            "id": "doc-007",
            "text": "Discharge Summary\nDiagnosis: Resolved"
        }
    ]

    # Process concurrently
    tasks = [agent.analyze(doc["id"], doc["text"]) for doc in documents]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    for i, result in enumerate(results):
        if isinstance(result, Exception):
            print(f"Document {i+1}: ERROR - {result}")
        else:
            print(f"Document {i+1}: {result.document_type}")


async def example_7_error_handling():
    """Proper error handling."""
    print("\n=== Example 7: Error Handling ===\n")

    agent = DocumentAgent()

    # Handle various error scenarios
    try:
        # Empty document
        analysis = await agent.analyze("empty-doc", "")
    except Exception as e:
        print(f"Empty document error: {type(e).__name__}")

    try:
        # Invalid provider
        bad_provider = LLMProviderFactory.create_provider("nonexistent")
    except ValueError as e:
        print(f"Invalid provider error: {e}")

    try:
        # Very large document
        huge_text = "A" * 10_000_000
        analysis = await agent.analyze("huge-doc", huge_text)
    except Exception as e:
        print(f"Large document error: {type(e).__name__}")


async def main():
    """Run all examples."""
    examples = [
        example_1_basic_usage,
        example_2_custom_llm_provider,
        example_3_validation,
        example_4_configuration_approach,
        example_5_provider_swapping,
        example_6_batch_processing,
        example_7_error_handling,
    ]

    for example in examples:
        try:
            await example()
        except Exception as e:
            print(f"Example error: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
