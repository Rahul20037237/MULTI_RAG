"""RBAC Policy client for enforcing access controls."""
from dataclasses import dataclass
from typing import Optional
from pipeline.models import Classification, UserContext


@dataclass
class PolicyResult:
    """Result of a policy query for a user."""
    permitted_roles: list[str]
    permitted_classifications: list[str]
    allowed_user_override: bool
    max_clearance_rank: int


# Clearance hierarchy
CLEARANCE_RANK = {
    Classification.PUBLIC.value: 0,
    Classification.INTERNAL.value: 1,
    Classification.CONFIDENTIAL.value: 2,
    Classification.RESTRICTED.value: 3,
}

# Role registry - which roles have access to which classifications
ROLE_REGISTRY: dict[str, list[str]] = {
    "admin": ["public", "internal", "confidential", "restricted"],
    "finance_analyst": ["public", "internal", "confidential"],
    "cfo": ["public", "internal", "confidential", "restricted"],
    "hr_manager": ["public", "internal", "confidential"],
    "employee": ["public", "internal"],
    "security_engineer": ["public", "internal", "restricted"],
    "executive": ["public", "internal", "confidential", "restricted"],
}


def get_policy(
    user: UserContext,
    api_url: Optional[str] = None,
) -> PolicyResult:
    """
    Get the access policy for a user.
    
    Args:
        user: UserContext containing user roles and clearance
        api_url: Optional external policy API URL (for future use)
        
    Returns:
        PolicyResult with permitted roles and classifications
    """
    # Determine max clearance rank
    max_rank = CLEARANCE_RANK.get(user.clearance.value, 0)
    
    # Get all classifications up to the user's clearance level
    permitted_classifications = [
        c for c, r in CLEARANCE_RANK.items() if r <= max_rank
    ]
    
    # Filter user's roles against the registry
    permitted_roles = [
        r for r in user.roles if r in ROLE_REGISTRY
    ]
    
    return PolicyResult(
        permitted_roles=permitted_roles,
        permitted_classifications=permitted_classifications,
        allowed_user_override=False,
        max_clearance_rank=max_rank,
    )
