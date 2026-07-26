from database import get_settings
from prompt_manager import PromptManager
from ingestion import get_db_connection_params, get_embedding_model
from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.postgres import PGVectorStore

# Track if instrumentor is already initialized
_instrumented = False

def init_tracing():
    global _instrumented
    if _instrumented:
        return
    
    try:
        from openinference.instrumentation.llama_index import LlamaIndexInstrumentor
        from opentelemetry import trace as otel_trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    except Exception as e:
        print(f"OpenTelemetry modules not loaded: {e}")
        return

    settings = get_settings()
    collector_endpoint = settings.get("arize_phoenix_url", "http://phoenix:6006")
    try:
        # Configure TracerProvider to send to Phoenix OTLP endpoint
        # http://phoenix:6006/v1/traces is standard for phoenix HTTP OTLP
        otlp_endpoint = f"{collector_endpoint}/v1/traces"
        exporter = OTLPSpanExporter(endpoint=otlp_endpoint)
        provider = TracerProvider()
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        otel_trace.set_tracer_provider(provider)
        
        # Instrument LlamaIndex
        LlamaIndexInstrumentor().instrument()
        _instrumented = True
        print(f"Arize Phoenix Tracing initialized to: {otlp_endpoint}")
    except Exception as e:
        print(f"Could not initialize OpenTelemetry/Phoenix tracing: {e}")

def search_knowledge_base(query: str) -> str:
    """Queries the PostgreSQL PGVector database for relevant chunks from the ingested documents."""
    settings = get_settings()
    db_params = get_db_connection_params()
    embed_model = get_embedding_model(settings)

    vector_store = PGVectorStore.from_params(
        host=db_params["host"],
        port=db_params["port"],
        database=db_params["dbname"],
        user=db_params["user"],
        password=db_params["password"],
        table_name="docling_embeddings",
        embed_dim=1536 if settings.get("embedding_provider") == "openai" else 768
    )

    try:
        index = VectorStoreIndex.from_vector_store(vector_store=vector_store, embed_model=embed_model)
        retriever = index.as_retriever(similarity_top_k=5)
        nodes = retriever.retrieve(query)
        
        results = []
        for n in nodes:
            file_name = n.node.metadata.get("file_name", "unknown")
            text = n.node.get_content()
            results.append(f"Source Document: {file_name}\nContent:\n{text}\n---\n")
        
        if not results:
            return "No relevant information found in the knowledge base."
        return "\n".join(results)
    except Exception as e:
        return f"Error retrieving context from knowledge base: {e}"

def get_crew_llm(settings):
    provider = settings.get("llm_provider", "ollama")
    ollama_url = settings.get("ollama_url", "http://host.docker.internal:11434")
    openai_key = settings.get("openai_api_key", "")
    openai_model = settings.get("openai_model", "gpt-4o")

    if provider == "openai" and openai_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(api_key=openai_key, model=openai_model)
    else:
        from langchain_community.llms import Ollama
        return Ollama(base_url=ollama_url, model="llama3")

def run_agentic_rag(query: str) -> str:
    from crewai import Agent, Task, Crew, Process
    from crewai.tools import tool

    @tool("Search Knowledge Base")
    def search_tool(q: str) -> str:
        return search_knowledge_base(q)

    # Initialize OpenTelemetry instrumentation for tracing
    init_tracing()
    
    settings = get_settings()
    llm = get_crew_llm(settings)

    # Dynamic Prompts retrieved from PromptManager (Arize Phoenix wrapper)
    researcher_role = PromptManager.get_prompt("researcher_role")
    researcher_goal = PromptManager.get_prompt("researcher_goal").format(query=query)
    researcher_backstory = PromptManager.get_prompt("researcher_backstory")

    writer_role = PromptManager.get_prompt("writer_role")
    writer_goal = PromptManager.get_prompt("writer_goal").format(query=query)
    writer_backstory = PromptManager.get_prompt("writer_backstory")

    # Define Crew agents
    researcher = Agent(
        role=researcher_role,
        goal=researcher_goal,
        backstory=researcher_backstory,
        tools=[search_tool],
        llm=llm,
        verbose=True
    )

    writer = Agent(
        role=writer_role,
        goal=writer_goal,
        backstory=writer_backstory,
        llm=llm,
        verbose=True
    )

    # Define tasks
    research_task = Task(
        description=f"Gather detailed facts, specifications, and data from the knowledge base to answer the user query: '{query}'",
        expected_output="A compiled list of facts and citations from matching documents.",
        agent=researcher
    )

    writing_task = Task(
        description=f"Synthesize the researcher's findings into a highly helpful, comprehensive response. Do not invent any facts. Make sure to attribute citations using '[Source: filename.pdf]' style. Answer the query: '{query}'",
        expected_output="The final markdown response containing complete details and citations.",
        agent=writer
    )

    # Instantiate crew
    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, writing_task],
        process=Process.sequential,
        verbose=True
    )

    result = crew.kickoff()
    return str(result)
