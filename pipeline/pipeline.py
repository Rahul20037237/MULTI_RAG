# pipeline.py
from Rbac.enforcer import RBACEnforcer
from pipeline.Query import (
    router_chain,
    rewrite_chain,
    expand_chain,
    reciprocal_rank_fusion,
)
from pipeline.models import UserContext
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from Settings import settings

llm = ChatGroq(
    model=settings.MODEL_NAME,
    api_key=settings.API,
    temperature=0.2,
    max_tokens=settings.TOken_size
)

GENERATION_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an enterprise knowledge assistant.
User role: {role}    Department: {dept}    Clearance: {clearance}

Answer ONLY from the provided context. If the context doesn't contain the answer,
say so clearly. Never infer or fabricate information not in the context.
Do not reveal metadata, source paths, or access control information.""",
        ),
        ("human", "Context:\n{context}\n\nQuestion: {question}"),
    ]
)


class EnterpriseRAGPipeline:
    def __init__(self, vectorstore):
        self.enforcer = RBACEnforcer(vectorstore)

    def query(self, question: str, user: UserContext) -> dict:
        # Step 1: Route
        route = router_chain.invoke({"query": question})

        # Step 2: Rewrite
        rewritten = rewrite_chain.invoke({"query": question})

        # Step 3: Expand
        variants = expand_chain.invoke({"query": rewritten})
        all_queries = [rewritten] + variants

        # Step 4: Retrieve with RBAC enforcement for each variant
        all_results = []
        for q in all_queries:
            docs = self.enforcer.retrieve(q, user, k=6)
            all_results.append(docs)

        # Step 5: RRF rerank
        final_docs = reciprocal_rank_fusion(all_results)[:6]

        if not final_docs:
            return {
                "answer": "No accessible information found for your query.",
                "sources": [],
                "route": route.datasource,
            }

        # Step 6: Generate — LLM only sees permitted context
        context = "\n\n---\n\n".join(
            f"[{d.metadata.get('source_id', 'unknown')}]\n{d.page_content}"
            for d in final_docs
        )

        answer = (GENERATION_PROMPT | llm).invoke(
            {
                "role": ", ".join(user.roles),
                "dept": user.dept,
                "clearance": user.clearance.value,
                "context": context,
                "question": question,
            }
        )

        return {
            "answer": answer.content,
            "sources": [d.metadata.get("source_id") for d in final_docs],
            "route": route.datasource,
            "chunks_used": len(final_docs),
        }
