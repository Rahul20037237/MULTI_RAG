# models.py
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class DataSourceType(str, Enum):
    PDF = "pdf"
    DATABASE = "database"
    JSON_LOG = "json_log"
    REPORT = "report"
    API = "api"
    TEXT = "text"


class Classification(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


@dataclass
class RBACMetadata:
    source_id: str
    source_type: DataSourceType
    owner_dept: str  # e.g. "finance", "engineering"
    classification: Classification
    allowed_roles: list[str]  # e.g. ["admin", "finance_analyst"]
    allowed_users: list[str] = field(default_factory=list)  # specific overrides
    data_domain: str = ""  # e.g. "payroll", "audit_logs"


@dataclass
class UserContext:
    user_id: str
    roles: list[str]
    dept: str
    clearance: Classification  # highest classification this user can see
