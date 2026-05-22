# query/pipeline.py
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel
from typing import Literal
from Settings import settings

llm = ChatGroq(
    model=settings.MODEL_NAME,
    api_key=settings.API,
    temperature=0,
    max_tokens=settings.TOken_size
)


# ── Router ──────────────────────────────────────────────────────────────────
class RouteDecision(BaseModel):
    datasource: Literal["pdf_docs", "database", "json_logs", "reports", "general"]
    reasoning: str


router_chain = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Route the query to the right enterprise data silo:
- pdf_docs: policy docs, contracts, manuals
- database: structured records, tables, metrics
- json_logs: event logs, audit trails, system events
- reports: financial/operational reports
- general: cross-silo or unclear""",
        ),
        ("human", "{query}"),
    ]
) | llm.with_structured_output(RouteDecision)

# ── Rewriter (step-back) ─────────────────────────────────────────────────────
rewrite_chain = (
    ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are an enterprise search expert.
Rewrite the query to be more precise for document retrieval.
Remove ambiguity. Use domain terminology. Return only the rewritten query.""",
            ),
            ("human", "Original query: {query}"),
        ]
    )
    | llm
    | StrOutputParser()
)

# ── Expander (multi-query) ───────────────────────────────────────────────────
expand_chain = (
    ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """Generate 3 alternative search queries for the enterprise knowledge base.
Each should approach the topic differently.
Return one query per line, no numbering.""",
            ),
            ("human", "Query: {query}"),
        ]
    )
    | llm
    | StrOutputParser()
    | (lambda x: [q.strip() for q in x.strip().split("\n") if q.strip()])
)


# ── RRF reranker ─────────────────────────────────────────────────────────────
def reciprocal_rank_fusion(results_list: list[list], k: int = 60) -> list:
    scores: dict[str, float] = {}
    doc_map: dict[str, object] = {}
    for results in results_list:
        for rank, doc in enumerate(results):
            key = doc.page_content[:200]
            scores[key] = scores.get(key, 0) + 1 / (rank + k)
            doc_map[key] = doc
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [doc_map[k] for k, _ in ranked]
