"""
Central enum definitions for JARVIS v1.
All repeated status/type strings are defined here and mapped to PostgreSQL ENUM types
via SQLAlchemy's native Enum support.
"""

import enum


# ── Identity & Access ──────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    owner = "owner"
    partner = "partner"
    guest = "guest"


class SessionType(str, enum.Enum):
    browser = "browser"
    voice = "voice"


class ActiveContext(str, enum.Enum):
    self_ = "self"
    household = "household"


class PermissionLevel(str, enum.Enum):
    allow = "allow"
    prompt = "prompt"
    deny = "deny"


class TtsProvider(str, enum.Enum):
    elevenlabs = "elevenlabs"
    openai = "openai"
    local = "local"


class HumorStyle(str, enum.Enum):
    dry = "dry"
    warm = "warm"
    none = "none"


# ── Business & Operations ──────────────────────────────────────────────────────

class BusinessType(str, enum.Enum):
    solar_sales = "solar_sales"
    roofing = "roofing"
    etsy = "etsy"
    ebay_arbitrage = "ebay_arbitrage"
    digital_products = "digital_products"
    real_estate = "real_estate"
    other = "other"


class BusinessStatus(str, enum.Enum):
    active = "active"
    planning = "planning"
    paused = "paused"
    closed = "closed"


class MetricSourceType(str, enum.Enum):
    manual = "manual"
    integration = "integration"
    derived = "derived"


class LeadSource(str, enum.Enum):
    manual = "manual"
    repcard = "repcard"
    notes = "notes"
    voice = "voice"
    referral = "referral"
    online = "online"


class LeadStage(str, enum.Enum):
    new = "new"
    contacted = "contacted"
    qualified = "qualified"
    proposal = "proposal"
    closed_won = "closed_won"
    closed_lost = "closed_lost"


class TaskDomain(str, enum.Enum):
    finance = "finance"
    business = "business"
    health = "health"
    research = "research"
    real_estate = "real_estate"
    planning = "planning"


class TaskPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TaskStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    done = "done"
    cancelled = "cancelled"


class TaskCreatedBy(str, enum.Enum):
    user = "user"
    agent = "agent"
    system = "system"


# ── Finance ────────────────────────────────────────────────────────────────────

class AccountType(str, enum.Enum):
    checking = "checking"
    savings = "savings"
    credit = "credit"
    loan = "loan"
    tracking = "tracking"
    investment = "investment"


class AccountSourceType(str, enum.Enum):
    manual = "manual"
    integration = "integration"


class DebtType(str, enum.Enum):
    auto = "auto"
    credit_card = "credit_card"
    personal = "personal"
    mortgage = "mortgage"
    student = "student"
    other = "other"


class DebtStatus(str, enum.Enum):
    open = "open"
    closed = "closed"


class AssetType(str, enum.Enum):
    vehicle = "vehicle"
    cash = "cash"
    property = "property"
    investment = "investment"
    equipment = "equipment"
    other = "other"


class GoalDomain(str, enum.Enum):
    finance = "finance"
    business = "business"
    health = "health"
    real_estate = "real_estate"


class GoalStatus(str, enum.Enum):
    active = "active"
    achieved = "achieved"
    paused = "paused"
    abandoned = "abandoned"


# ── Health ─────────────────────────────────────────────────────────────────────

class HabitDomain(str, enum.Enum):
    health = "health"
    finance = "finance"
    business = "business"
    planning = "planning"


class HabitFrequency(str, enum.Enum):
    daily = "daily"
    weekly = "weekly"
    weekdays = "weekdays"
    custom = "custom"


class CompletionType(str, enum.Enum):
    minimum = "minimum"
    full = "full"


# ── Research & Doctrine ────────────────────────────────────────────────────────

class SourceType(str, enum.Enum):
    news = "news"
    rss = "rss"
    blog = "blog"
    publication = "publication"
    doc = "doc"
    api = "api"


class DomainCategory(str, enum.Enum):
    macro = "macro"
    ai = "ai"
    solar = "solar"
    real_estate = "real_estate"
    health = "health"
    finance = "finance"
    ecommerce = "ecommerce"
    general = "general"


class BriefingType(str, enum.Enum):
    morning_intelligence = "morning_intelligence"
    custom = "custom"


class BriefingStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


class BriefingCategory(str, enum.Enum):
    finance = "finance"
    macro = "macro"
    ai = "ai"
    solar = "solar"
    real_estate = "real_estate"
    health = "health"
    ecommerce = "ecommerce"
    business = "business"


class DocDomain(str, enum.Enum):
    finance = "finance"
    business = "business"
    health = "health"
    real_estate = "real_estate"


class ResearchRunType(str, enum.Enum):
    scheduled = "scheduled"
    manual = "manual"


class ResearchStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


# ── Knowledge & Memory ─────────────────────────────────────────────────────────

class DocType(str, enum.Enum):
    note = "note"
    transcript = "transcript"
    report = "report"
    source_capture = "source_capture"


class MemoryType(str, enum.Enum):
    preference = "preference"
    constraint = "constraint"
    goal_context = "goal_context"
    pattern = "pattern"


# ── Agents & Automation ────────────────────────────────────────────────────────

class AgentRunType(str, enum.Enum):
    interactive = "interactive"
    scheduled = "scheduled"
    background = "background"


class AgentRunStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


class AutomationMode(str, enum.Enum):
    auto = "auto"
    prompt = "prompt"
    deny = "deny"


class RiskLevel(str, enum.Enum):
    safe = "safe"
    supervised = "supervised"
    restricted = "restricted"


class ApprovalStatus(str, enum.Enum):
    auto = "auto"
    approved = "approved"
    denied = "denied"
    pending = "pending"


class VisibilityScope(str, enum.Enum):
    private = "private"         # only the owner_user_id
    household = "household"     # all household members
    business = "business"       # members linked to a business
