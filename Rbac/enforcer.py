# rbac/enforcer.py
"""
RBAC enforcer: policy-driven, audit-logged, belt-and-suspenders.

Flow:
  1. Fetch PolicyResult from policy_client (cached, ~30s TTL)
  2. Build Chroma pre-filter from PolicyResult
  3. similarity_search_with_relevance_scores (score-gated)
  4. _post_filter: second pass in Python — eliminates any Chroma filter edge cases
  5. Write audit record for every retrieval decision
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

from langchain_core.documents import Document

from pipeline.models import Classification, UserContext
from Rbac.policy_client import PolicyResult, get_policy

logger = logging.getLogger(__name__)

# Clearance hierarchy — single source of truth
CLEARANCE_RANK: dict[Classification, int] = {
    Classification.PUBLIC: 0,
    Classification.INTERNAL: 1,
    Classification.CONFIDENTIAL: 2,
    Classification.RESTRICTED: 3,
}

DEFAULT_K = 8
MIN_RELEVANCE_SCORE = 0.0  # Accept all matches (ChromaDB uses cosine distance, can be negative)


class RBACEnforcer:
    def __init__(
        self,
        vectorstore,
        audit_logger: Optional[logging.Logger] = None,
        min_score: float = MIN_RELEVANCE_SCORE,
        policy_api_url: Optional[str] = None,
    ):
        self.vectorstore = vectorstore
        self.audit = audit_logger or logging.getLogger("rbac.audit")
        self.min_score = min_score
        self.policy_api_url = policy_api_url  # None → uses default from policy_client

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def retrieve(
        self, query: str, user: UserContext, k: int = DEFAULT_K
    ) -> list[Document]:
        """Return documents the user is permitted to see, ranked by relevance."""
        policy = get_policy(
            user, **({"api_url": self.policy_api_url} if self.policy_api_url else {})
        )

        chroma_filter = self._build_filter(policy, user)
        raw_hits = self._search(query, chroma_filter, k)
        safe_docs = self._post_filter(raw_hits, policy, user)

        self._audit(user, query, policy, raw_hits, safe_docs)
        return safe_docs

    # ------------------------------------------------------------------
    # Filter construction — built from PolicyResult, not from UserContext
    # ------------------------------------------------------------------

    def _build_filter(self, policy: PolicyResult, user: UserContext) -> dict:
        """
        Chroma pre-filter.  Only documents that pass ALL of:
          - classification is in the user's permitted set
          - at least one of: role match, user override, or public doc

        NOTE: Chroma stores allowed_roles as a list. $in checks if the
        metadata value is in a given list — it does NOT do list intersection.
        We use $contains per role and combine with $or.
        """
        if not policy.permitted_classifications:
            # Deny-all: use an impossible filter
            return {"classification": {"$eq": "__DENY_ALL__"}}

        # One $contains condition per permitted role
        role_conditions = [
            {"allowed_roles": {"$contains": role}} for role in policy.permitted_roles
        ]

        # User-level direct override
        user_condition = {"allowed_users": {"$contains": user.user_id}}

        # Public docs are always accessible regardless of roles
        public_condition = {"classification": {"$eq": Classification.PUBLIC.value}}

        access_or_conditions = role_conditions + [user_condition, public_condition]

        return {
            "$and": [
                # Must pass classification clearance ceiling
                {"classification": {"$in": policy.permitted_classifications}},
                # Must pass at least one access path
                {"$or": access_or_conditions},
            ]
        }

    # ------------------------------------------------------------------
    # Vector search with score gating
    # ------------------------------------------------------------------

    def _search(self, query: str, chroma_filter: dict, k: int) -> list[Document]:
        """Run similarity search, attach relevance scores, drop weak hits."""
        try:
            hits = self.vectorstore.similarity_search_with_relevance_scores(
                query, k=k, filter=chroma_filter
            )
        except Exception as exc:
            logger.error("Vectorstore search failed: %s", exc, exc_info=True)
            return []

        results = []
        for doc, score in hits:
            if score < self.min_score:
                logger.debug(
                    "Dropping doc below score threshold: %.3f < %.3f",
                    score,
                    self.min_score,
                )
                continue
            doc.metadata["relevance_score"] = round(score, 4)
            results.append(doc)

        return results

    # ------------------------------------------------------------------
    # Post-retrieval double-check (belt-and-suspenders)
    # ------------------------------------------------------------------

    def _post_filter(
        self, docs: list[Document], policy: PolicyResult, user: UserContext
    ) -> list[Document]:
        """Python-level re-verification — catches any Chroma filter edge cases.

        This is intentionally redundant with the pre-filter.  It exists because
        metadata corruption or Chroma version quirks can cause pre-filters to
        pass docs they shouldn't.  The post-filter is the final hard gate.
        """
        safe = []
        for doc in docs:
            # Extract metadata
            classification = doc.metadata.get("classification", "public")
            allowed_roles = doc.metadata.get("allowed_roles", [])
            allowed_users = doc.metadata.get("allowed_users", [])

            # Check classification clearance
            if classification not in policy.permitted_classifications:
                logger.warning(
                    "Post-filter rejected doc: classification %s not in %s",
                    classification,
                    policy.permitted_classifications,
                )
                continue

            # Check access: role match OR user override OR public
            has_role = any(r in policy.permitted_roles for r in allowed_roles)
            has_user = user.user_id in allowed_users
            is_public = classification == Classification.PUBLIC.value

            if not (has_role or has_user or is_public):
                logger.warning(
                    "Post-filter rejected doc: no access (roles=%s, user=%s, public=%s)",
                    has_role,
                    has_user,
                    is_public,
                )
                continue

            safe.append(doc)

        return safe

    # ------------------------------------------------------------------
    # Audit logging
    # ------------------------------------------------------------------

    def _audit(
        self,
        user: UserContext,
        query: str,
        policy: PolicyResult,
        raw_hits: list[Document],
        safe_docs: list[Document],
    ) -> None:

        dropped = len(raw_hits) - len(safe_docs)
        self.audit.info(
            "RBAC_RETRIEVAL",
            extra={
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "user_id": user.user_id,
                "user_roles": user.roles,
                "user_clearance": user.clearance.value,
                "query_preview": query[:120],
                "pre_filter_hits": len(raw_hits),
                "post_filter_hits": len(safe_docs),
                "post_filter_dropped": dropped,
                "returned_sources": [
                    d.metadata.get("source_file", "unknown") for d in safe_docs
                ],
            },
        )
