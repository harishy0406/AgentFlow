from typing import List, Optional, Dict, Any, Union
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Artifact Sections
# ---------------------------------------------------------------------------

class ArtifactSectionBase(BaseModel):
    section_key: str
    content: str
    content_hash: str

class ArtifactSectionCreate(ArtifactSectionBase):
    pass

class ArtifactSectionUpdate(BaseModel):
    """Used for PATCH /sections/{section_id}"""
    content: str

class ArtifactSection(ArtifactSectionBase):
    id: UUID
    artifact_node_id: UUID
    updated_at: datetime
    traces_to_ids: List[UUID] = []  # simplified list of upstream IDs

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Artifact Nodes
# ---------------------------------------------------------------------------

class ArtifactNodeBase(BaseModel):
    artifact_type: str
    version: int = 1
    status: str = "fresh"
    quality_signal_score: Optional[float] = None
    generated_by_model: Optional[str] = None

class ArtifactNodeCreate(ArtifactNodeBase):
    project_id: UUID

class ArtifactNode(ArtifactNodeBase):
    id: UUID
    project_id: UUID
    updated_at: datetime
    sections: List[ArtifactSection] = []

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

class ProjectBase(BaseModel):
    name: str
    brief: str
    clarifications: Optional[str] = None
    workspace_id: Optional[UUID] = None

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: UUID
    workspace_id: Optional[UUID] = None
    created_at: datetime
    artifact_nodes: List[ArtifactNode] = []

    model_config = ConfigDict(from_attributes=True)


class ClarifyRequest(BaseModel):
    brief: str
    template_id: Optional[str] = None


class ProjectSeedTemplateCreate(BaseModel):
    template_id: Optional[str] = None
    name: str
    brief: str
    clarifications: Optional[str] = None



# ---------------------------------------------------------------------------
# Phase 2: Version history & rollback
# ---------------------------------------------------------------------------

class ArtifactVersionOut(BaseModel):
    id: UUID
    artifact_node_id: UUID
    section_id: UUID
    version: int
    content: str
    content_hash: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RollbackRequest(BaseModel):
    """Request body for rolling back a section to a prior version."""
    target_version: int


class RollbackResponse(BaseModel):
    section_id: str
    rolled_back_to_version: int
    content: str



# ---------------------------------------------------------------------------
# Phase 2: Dependency graph view
# ---------------------------------------------------------------------------

class GraphNodeOut(BaseModel):
    """Simplified node representation for the graph visualization endpoint."""
    id: UUID
    artifact_type: str
    version: int
    status: str
    section_count: int

class GraphEdgeOut(BaseModel):
    """An edge in the dependency graph."""
    from_artifact_type: str
    to_artifact_type: str

class DependencyGraphOut(BaseModel):
    """Full graph payload returned by GET /projects/{id}/graph."""
    nodes: List[GraphNodeOut]
    edges: List[GraphEdgeOut]


# ---------------------------------------------------------------------------
# Phase 3: Routing decisions
# ---------------------------------------------------------------------------

class RoutingDecisionOut(BaseModel):
    """A single routing decision made by the Quality-Signal Router."""
    artifact_type: str
    chosen_provider: str
    chosen_model: str
    predicted_quality_signal: float
    estimated_cost_usd: float
    rationale: str


class RegenerationResult(BaseModel):
    """Returned by the section-edit endpoint to describe what was regenerated."""
    edited_section_id: str
    content_changed: bool
    dirty_sections: List[str] = []
    regenerated_artifacts: List[str] = []
    routing_decisions: List[RoutingDecisionOut] = []


# ---------------------------------------------------------------------------
# Phase 3: Metrics
# ---------------------------------------------------------------------------

class ArtifactMetrics(BaseModel):
    """Per-artifact-type metrics."""
    artifact_type: str
    avg_quality_signal: Optional[float] = None
    total_generations: int = 0
    total_cost_usd: Optional[float] = None
    avg_latency_ms: Optional[float] = None
    last_model_used: Optional[str] = None

class ProjectMetrics(BaseModel):
    """Per-project metrics response."""
    project_id: UUID
    total_cost_usd: Optional[float] = None
    total_generations: int = 0
    artifact_metrics: List[ArtifactMetrics] = []

class ProviderModelOut(BaseModel):
    """A model entry from the provider registry."""
    provider: str
    model_name: str
    cost_per_input_token: float
    cost_per_output_token: float
    max_context_tokens: int

class ProviderOut(BaseModel):
    """A provider entry from the registry."""
    name: str
    is_available: bool
    models: List[ProviderModelOut]


# ---------------------------------------------------------------------------
# Phase 4: Consistency Auditor & Drift Records
# ---------------------------------------------------------------------------

class DriftRecordOut(BaseModel):
    """Response model for a drift record."""
    id: UUID
    project_id: UUID
    check_name: str
    artifact_a_id: UUID
    artifact_b_id: UUID
    section_a_id: Optional[UUID] = None
    section_b_id: Optional[UUID] = None
    description: str
    severity: str
    status: str
    detected_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AuditRuleResult(BaseModel):
    """Result of running a single validation rule."""
    rule: str
    status: str
    severity: Optional[str] = None
    artifact_a: Optional[str] = None
    artifact_b: Optional[str] = None
    drifts_found: int = 0
    stale_cleared: Optional[int] = None
    drift_descriptions: List[str] = []
    reason: Optional[str] = None


class AuditResult(BaseModel):
    """Summary of a full audit run."""
    project_id: UUID
    total_rules_checked: int
    total_drifts_found: int
    rules: List[AuditRuleResult]


class DriftFixResult(BaseModel):
    """Result of a micro-regeneration auto-fix attempt."""
    drift_id: str
    status: str
    target_artifact: Optional[str] = None
    target_section_id: Optional[str] = None
    fix_verified: Optional[bool] = None
    latency_ms: Optional[int] = None
    model_used: Optional[str] = None
    message: Optional[str] = None


# ---------------------------------------------------------------------------
# Phase 6: Evaluation
# ---------------------------------------------------------------------------

class EvalResultOut(BaseModel):
    id: UUID
    project_id: UUID
    scenario_type: str
    cost_usd: float
    latency_ms: int
    quality_score: Optional[float] = None
    drifts_detected: int

    model_config = ConfigDict(from_attributes=True)


class EvalRunOut(BaseModel):
    id: UUID
    run_name: str
    baseline_type: str
    total_cost_usd: float
    total_latency_ms: int
    avg_quality_score: Optional[float] = None
    total_drifts: int
    completed_at: datetime
    results: List[EvalResultOut] = []

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Phase 7: Code File Updates
# ---------------------------------------------------------------------------

class CodeFileUpdate(BaseModel):
    path: str
    content: str


class CodeFileUpdateOut(BaseModel):
    status: str
    path: str
    updated_at: datetime
    message: str


# ---------------------------------------------------------------------------
# Project Health & Readiness Scorecard
# ---------------------------------------------------------------------------

class ProjectHealthOut(BaseModel):
    project_id: UUID
    project_name: str
    overall_readiness_pct: float
    readiness_label: str
    artifact_completion_pct: float
    artifacts_generated: int
    total_expected_artifacts: int
    consistency_score_pct: float
    open_drifts_count: int
    avg_quality_score: float
    codebase_status: str
    health_summary: List[str] = []


# ---------------------------------------------------------------------------
# Code Verification & Smoke Testing
# ---------------------------------------------------------------------------

class FileVerificationOut(BaseModel):
    path: str
    file_type: str
    status: str
    message: str
    line_count: int
    symbols_count: int


class CodeVerificationOut(BaseModel):
    project_slug: str
    all_passed: bool
    total_files: int
    passed_files: int
    failed_files: int
    verification_score_pct: float
    results: List[FileVerificationOut] = []


# ---------------------------------------------------------------------------
# Project Activity Timeline & Audit Trail
# ---------------------------------------------------------------------------

class TimelineEventOut(BaseModel):
    id: str
    event_type: str
    title: str
    description: str
    timestamp: datetime
    badge_type: str
    details: Optional[Dict[str, Any]] = None


class ProjectTimelineOut(BaseModel):
    project_id: UUID
    project_name: str
    total_events: int
    events: List[TimelineEventOut] = []


# ---------------------------------------------------------------------------
# Project AI Assistant & Q&A Chat
# ---------------------------------------------------------------------------

class ProjectChatInput(BaseModel):
    message: str
    history: Optional[List[Dict[str, str]]] = []


class ProjectChatOut(BaseModel):
    project_id: UUID
    reply: str
    referenced_artifacts: List[str] = []


class ProjectChatModifyInput(BaseModel):
    instruction: str
    target_artifact: Optional[str] = None  # e.g., "DB_SCHEMA", "API_SPEC", "PRD", "SDD", "USER_STORIES", "TASKS", "CODE_GENERATION"
    target_section_key: Optional[str] = None


class ProjectChatModifyOut(BaseModel):
    project_id: str
    status: str = "success"  # success, no_change, error
    target_artifact: str
    target_section_id: str
    target_section_key: str
    diff_summary: str
    explanation: str
    message: str = ""
    previous_section_content: Optional[str] = None
    updated_section_content: Optional[str] = None
    cascaded_downstream_artifacts: List[str] = []
    regenerated_artifacts: List[str] = []
    routing_decisions: List[Dict[str, Any]] = []
    rescaffolded_files_count: int = 0


# ---------------------------------------------------------------------------
# Project Cloning & Templates
# ---------------------------------------------------------------------------

class ProjectCloneInput(BaseModel):
    new_name: Optional[str] = None


class ProjectTemplateOut(BaseModel):
    id: str
    title: str
    category: str
    description: str
    suggested_brief: str
    sample_clarifications: Dict[str, str] = {}


# ---------------------------------------------------------------------------
# Token Usage & Cost Analytics
# ---------------------------------------------------------------------------

class ModelUsageBreakdown(BaseModel):
    model_name: str
    provider: str
    calls_count: int
    total_tokens: int
    total_cost_usd: float
    avg_latency_ms: float


class ArtifactCostBreakdown(BaseModel):
    artifact_type: str
    cost_usd: float
    tokens_used: int
    latency_ms: float


class ProjectAnalyticsOut(BaseModel):
    project_id: UUID
    project_name: str
    total_tokens_used: int
    total_cost_usd: float
    total_latency_ms: int
    estimated_frontier_cost_usd: float
    cost_savings_pct: float
    by_model: List[ModelUsageBreakdown] = []
    by_artifact: List[ArtifactCostBreakdown] = []


# ---------------------------------------------------------------------------
# Database Schema Migrations & DDL
# ---------------------------------------------------------------------------

class ProjectMigrationOut(BaseModel):
    project_id: UUID
    project_slug: str
    revision_id: str
    tables_count: int
    tables: List[str] = []
    sql_file_path: str
    alembic_file_path: str
    sql_ddl: str
    alembic_script: str


# ---------------------------------------------------------------------------
# Multi-Project Workspaces & Cross-Service Contracts
# ---------------------------------------------------------------------------

class WorkspaceCreate(BaseModel):
    name: str
    description: Optional[str] = None


class WorkspaceOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    created_at: datetime
    projects_count: int = 0
    projects: List[Project] = []

    model_config = ConfigDict(from_attributes=True)


class CrossServiceLink(BaseModel):
    source_service: str
    target_service: str
    relation: str
    contract_status: str


class WorkspaceContractsOut(BaseModel):
    workspace_id: UUID
    workspace_name: str
    total_projects: int
    all_contracts_valid: bool
    services: List[Dict[str, Any]] = []
    cross_service_links: List[CrossServiceLink] = []
    validation_message: str


# ---------------------------------------------------------------------------
# Dynamic Mock API Sandbox Schemas
# ---------------------------------------------------------------------------

class MockApiRequest(BaseModel):
    method: str = "GET"
    path: str = "/"
    body: Optional[Dict[str, Any]] = None
    query_params: Optional[Dict[str, str]] = None
    headers: Optional[Dict[str, str]] = None
    simulate_status: Optional[int] = None


class MockApiResponse(BaseModel):
    status_code: int
    status_text: str
    method: str
    path: str
    matched_contract: bool
    route_description: str
    latency_ms: int
    response_headers: Dict[str, str]
    response_body: Any
    available_routes_count: int


# ---------------------------------------------------------------------------
# OWASP & AST Security Vulnerability Scanner Schemas
# ---------------------------------------------------------------------------

class SecurityVulnerability(BaseModel):
    id: str
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    owasp_category: str
    cwe_id: str
    layer: Optional[str] = "Application"
    file_target: str
    line_number: Optional[int] = None
    snippet: Optional[str] = None
    description: str
    remediation: str
    suggested_patch: Optional[str] = None
    effort_estimate: Optional[str] = "Low (15 mins)"


class SecurityAuditReport(BaseModel):
    project_id: UUID
    project_name: str
    overall_score: int  # 0 - 100
    security_grade: str  # A+, A, B, C, F
    total_vulnerabilities: int
    severity_counts: Dict[str, int]
    scanned_artifacts_count: int
    vulnerabilities: List[SecurityVulnerability] = []
    remediation_status: str
    timestamp: str


class AttackSurfaceAnalysis(BaseModel):
    public_routes_count: int
    authenticated_routes_count: int
    database_tables_count: int
    external_egress_calls_count: int
    unrestricted_inputs_count: int
    attack_surface_rating: str  # MINIMAL, MODERATE, ELEVATED
    key_exposure_vectors: List[str] = []


class StrideThreatItem(BaseModel):
    category: str  # Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege
    threat_scenario: str
    mitigation_control: str
    status: str  # MITIGATED, MONITORED, ACTION_REQUIRED


class ComplianceFrameworkAlignment(BaseModel):
    framework: str
    coverage_percentage: int
    passed_controls: int
    total_controls: int
    status: str  # COMPLIANT, PARTIALLY_COMPLIANT


class SecurityAnalysisOut(BaseModel):
    audit_report: SecurityAuditReport
    attack_surface: AttackSurfaceAnalysis
    stride_threats: List[StrideThreatItem] = []
    compliance_frameworks: List[ComplianceFrameworkAlignment] = []
    defense_in_depth_layers: Dict[str, int] = {}
    analyzed_at: str


# ---------------------------------------------------------------------------
# Performance Benchmarking & Load Testing Schemas
# ---------------------------------------------------------------------------

class LoadTestRequest(BaseModel):
    target_endpoint: Optional[str] = "/api/v1/projects"
    method: str = "GET"
    virtual_users: int = 50
    duration_seconds: int = 10
    ramp_up_seconds: int = 2
    scenario: Optional[str] = "load"
    payload_body: Optional[Dict[str, Any]] = None


class LatencyPercentiles(BaseModel):
    p50_ms: float
    p90_ms: float
    p95_ms: float
    p99_ms: float
    min_ms: float
    max_ms: float
    avg_ms: float


class OptimizationRecommendation(BaseModel):
    category: str  # CACHING, DATABASE, ASYNC, GATEWAY
    title: str
    impact: str  # HIGH, MEDIUM, LOW
    description: str
    code_example: Optional[str] = None


class SlaEvaluation(BaseModel):
    status: str  # PASS, BREACHED
    p95_target_ms: float = 200.0
    p95_actual_ms: float
    p95_passed: bool
    error_rate_target_pct: float = 1.0
    error_rate_actual_pct: float
    error_rate_passed: bool
    summary: str


class LoadTestResult(BaseModel):
    id: str
    project_id: UUID
    project_name: str
    target_endpoint: str
    method: str
    virtual_users: int
    duration_seconds: int
    scenario: Optional[str] = "load"
    total_requests: int
    successful_requests: int
    failed_requests: int
    requests_per_sec: float
    error_rate_pct: float
    throughput_mb_per_sec: float
    latencies: LatencyPercentiles
    status_distribution: Dict[str, int]
    recommendations: List[OptimizationRecommendation] = []
    sla_evaluation: Optional[SlaEvaluation] = None
    k6_script_code: Optional[str] = None
    timestamp: str


# ---------------------------------------------------------------------------
# Multi-Language Client SDK Generator Schemas
# ---------------------------------------------------------------------------

class SdkFile(BaseModel):
    path: str
    content: str
    language: str  # typescript, python, curl, json


class SdkBundleOut(BaseModel):
    project_id: UUID
    project_name: str
    language: str  # typescript, python, curl
    package_name: str
    install_command: str
    readme_snippet: str
    files: List[SdkFile] = []
    routes_count: int


class SdkCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    available_languages: List[str]
    packages: Dict[str, SdkBundleOut]


# ---------------------------------------------------------------------------
# Webhook & Event Broker Schemas
# ---------------------------------------------------------------------------

class EventDefinition(BaseModel):
    event_type: str
    entity: str
    action: str
    schema_spec: Dict[str, Any]
    description: str


class WebhookDeliverySimulationRequest(BaseModel):
    event_type: str
    target_url: str = "https://api.example.com/webhooks"
    secret_key: Optional[str] = "whsec_agentflow_default_secret_key"
    custom_payload: Optional[Dict[str, Any]] = None


class WebhookDeliveryResult(BaseModel):
    delivery_id: str
    event_type: str
    target_url: str
    timestamp: str
    headers: Dict[str, str]
    payload: Dict[str, Any]
    hmac_signature: str
    status_code: int
    duration_ms: float
    delivered: bool
    retry_policy: Dict[str, Any]


class WebhookSignRequest(BaseModel):
    payload: Union[Dict[str, Any], str]
    secret: str
    timestamp: Optional[int] = None


class WebhookSignResponse(BaseModel):
    timestamp: int
    signature: str
    versioned_signature: str
    raw_hex: str
    v1_hex: str


class WebhookVerifyRequest(BaseModel):
    payload: Union[Dict[str, Any], str]
    signature: str
    secret: str
    timestamp: Optional[int] = None
    tolerance_seconds: Optional[int] = 300


class WebhookVerifyResponse(BaseModel):
    valid: bool
    reason: str
    computed_signature: str
    timestamp_checked: bool
    skew_seconds: Optional[float] = None



class EventCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    events: List[EventDefinition] = []
    dispatcher_code: str
    consumer_code: str
    consumer_code_by_lang: Optional[Dict[str, str]] = None
    broker_docker_compose: str


# ---------------------------------------------------------------------------
# OpenTelemetry & APM Observability Schemas
# ---------------------------------------------------------------------------

class TelemetryMetricSpec(BaseModel):
    name: str
    type: str  # COUNTER, HISTOGRAM, GAUGE
    description: str
    labels: List[str] = []


class TelemetryBundleOut(BaseModel):
    project_id: UUID
    project_name: str
    collector_config_yaml: str
    prometheus_config_yaml: str
    middleware_python_code: str
    docker_compose_yaml: str
    grafana_dashboard_json: Dict[str, Any]
    metrics_catalog: List[TelemetryMetricSpec] = []


# ---------------------------------------------------------------------------
# Semantic API Changelog & Breaking Change Detector Schemas
# ---------------------------------------------------------------------------

class ApiChangeItem(BaseModel):
    category: str  # BREAKING, NON_BREAKING_ADD, DEPRECATION, MODIFICATION
    endpoint: str
    method: str
    description: str
    impact: str  # HIGH, MEDIUM, LOW
    remediation: Optional[str] = None


class SemVerRecommendation(BaseModel):
    current_version: str
    suggested_version: str
    bump_type: str  # MAJOR, MINOR, PATCH
    rationale: str


class ChangelogReport(BaseModel):
    project_id: UUID
    project_name: str
    version_tag: str
    semver: SemVerRecommendation
    breaking_changes_count: int
    total_changes_count: int
    changes: List[ApiChangeItem] = []
    markdown_changelog: str
    release_notes: str


class BreakingChangeCheckRequest(BaseModel):
    previous_api_spec: Optional[str] = None
    updated_api_spec: str


# ---------------------------------------------------------------------------
# Multi-Cloud Infrastructure as Code (Terraform & Kubernetes) Schemas
# ---------------------------------------------------------------------------

class IacFile(BaseModel):
    path: str
    content: str
    provider: str  # aws, gcp, kubernetes, env
    description: Optional[str] = None


class IacBundleOut(BaseModel):
    project_id: UUID
    project_name: str
    provider: str  # aws, gcp, kubernetes, env
    files: List[IacFile] = []
    deployment_steps: List[str] = []


class IacCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    available_providers: List[str] = []
    packages: Dict[str, IacBundleOut] = {}


# ---------------------------------------------------------------------------
# Architecture Decision Records (ADR) Schemas
# ---------------------------------------------------------------------------

class ArchitectureDecisionRecord(BaseModel):
    id: str  # e.g. "ADR-0001"
    title: str
    status: str  # ACCEPTED, PROPOSED, DEPRECATED, SUPERSEDED
    date: str
    deciders: List[str] = []
    context: str
    decision_drivers: List[str] = []
    considered_options: List[str] = []
    decision_outcome: str
    consequences_positive: List[str] = []
    consequences_negative: List[str] = []
    markdown_content: str


class AdrCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    total_adrs: int
    adrs: List[ArchitectureDecisionRecord] = []
    index_markdown: str


# ---------------------------------------------------------------------------
# GraphQL Schema & Resolvers Generator Schemas
# ---------------------------------------------------------------------------

class GraphQLFieldMeta(BaseModel):
    name: str
    type_name: str
    is_nullable: bool = True
    is_list: bool = False
    description: Optional[str] = None


class GraphQLTypeMeta(BaseModel):
    name: str
    kind: str  # OBJECT, INPUT_OBJECT, ENUM, UNION
    fields: List[GraphQLFieldMeta] = []
    description: Optional[str] = None


class GraphQLSchemaOut(BaseModel):
    project_id: UUID
    project_name: str
    schema_sdl: str
    types: List[GraphQLTypeMeta] = []
    queries_count: int
    mutations_count: int
    query_examples: str
    resolver_code_python: str
    resolver_code_typescript: str


# ---------------------------------------------------------------------------
# API Gateway Policies & Reverse Proxy Configuration Schemas
# ---------------------------------------------------------------------------

class GatewayConfigFile(BaseModel):
    target: str  # kong, nginx, envoy, traefik
    filename: str
    content: str
    format: str  # yaml, conf
    description: str
    rate_limit_policy: Optional[str] = None
    cors_enabled: bool = True
    auth_policy: Optional[str] = None


class GatewayCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    available_targets: List[str] = []
    configs: Dict[str, GatewayConfigFile] = {}
    summary_markdown: str


# ---------------------------------------------------------------------------
# Contract-Driven Synthetic Seed Data & Factory Generator Schemas
# ---------------------------------------------------------------------------

class SeedEntityData(BaseModel):
    table_name: str
    row_count: int
    sample_records: List[Dict[str, Any]] = []


class SeedDataCatalogOut(BaseModel):
    project_id: UUID
    project_name: str
    total_records: int
    entities: List[SeedEntityData] = []
    sql_script: str
    json_fixture: str
    python_factory_code: str
    typescript_seed_code: str


# ---------------------------------------------------------------------------
# AI Chat-to-Modify / Copilot Edit Schemas
# ---------------------------------------------------------------------------

class ProjectChatModifyInput(BaseModel):
    instruction: str
    target_artifact: Optional[str] = "AUTO"
    target_section_key: Optional[str] = None


class ProjectChatModifyOut(BaseModel):
    project_id: str
    status: str = "success"
    target_artifact: str
    target_section_id: str
    target_section_key: str
    diff_summary: str
    explanation: str
    message: str = ""
    previous_section_content: Optional[str] = None
    updated_section_content: Optional[str] = None
    cascaded_downstream_artifacts: List[str] = []
    regenerated_artifacts: List[str] = []
    routing_decisions: List[Dict[str, Any]] = []
    rescaffolded_files_count: int = 0


# ---------------------------------------------------------------------------
# Presentation Deck Metadata Schemas
# ---------------------------------------------------------------------------

class PresentationSlideMetadata(BaseModel):
    slide_number: int
    title: str
    section_anchor: str
    description: str


class PresentationDeckMetadata(BaseModel):
    project_id: UUID
    project_name: str
    format: str = "landscape"
    page_size: str = "Letter (11 x 8.5 in / 792 x 612 pt)"
    total_slides: int = 10
    theme: str = "Executive Dark Midnight (#0B0F17)"
    supported_themes: List[str] = ["dark", "light"]
    branding: Dict[str, Any]
    slides: List[PresentationSlideMetadata]
    artifact_nodes_count: int
    readiness_status: str
    download_url: str
    preview_url: str
    generated_at: str


# ---------------------------------------------------------------------------
# Architecture Blueprint Markdown Specification Schemas
# ---------------------------------------------------------------------------

class MarkdownBlueprintOut(BaseModel):
    project_id: UUID
    project_name: str
    project_slug: str
    markdown_content: str
    character_count: int
    line_count: int
    sections_count: int
    generated_at: str
    download_url: str


# ---------------------------------------------------------------------------
# System Health & Provider Diagnostics Schemas
# ---------------------------------------------------------------------------

class SystemHealthOut(BaseModel):
    status: str
    version: str
    timestamp: str
    database_status: str
    database_latency_ms: float
    projects_count: int
    providers_count: int
    available_providers_count: int
    templates_count: int


class ProviderDiagnosticItem(BaseModel):
    name: str
    models_count: int
    models: List[str]
    is_available: bool


class SystemDiagnosticsOut(BaseModel):
    status: str
    version: str
    timestamp: str
    database: Dict[str, Any]
    providers: List[ProviderDiagnosticItem]
    templates: List[str]
    storage: Dict[str, Any]


# ---------------------------------------------------------------------------
# Cloud FinOps & Multi-Cloud Infrastructure Cost Estimator Schemas
# ---------------------------------------------------------------------------

class CostLineItemOut(BaseModel):
    category: str
    service: str
    monthly_usd: float
    notes: str


class CloudProviderCostOut(BaseModel):
    provider: str
    monthly_total_usd: float
    annual_on_demand_usd: float
    annual_reserved_usd: float
    annual_savings_usd: float
    reserved_discount_pct: int
    line_items: List[CostLineItemOut]


class FinOpsRecommendationOut(BaseModel):
    title: str
    impact: str
    detail: str


class ProjectCostEstimateOut(BaseModel):
    project_id: str
    project_name: str
    tier: str
    tier_label: str
    estimated_rps: str
    detected_signals: Dict[str, Any]
    recommended_provider: str
    lowest_monthly_usd: float
    providers: List[CloudProviderCostOut]
    finops_recommendations: List[FinOpsRecommendationOut]
    generated_at: str


# ---------------------------------------------------------------------------
# Kubernetes Helm Chart Generator Schemas
# ---------------------------------------------------------------------------

class HelmChartBundleOut(BaseModel):
    project_id: str
    project_name: str
    chart_name: str
    version: str
    app_version: str
    file_count: int
    files: Dict[str, str]
    deployment_steps: List[str]


# ---------------------------------------------------------------------------
# Project Architectural Velocity & Quality Signal Schemas
# ---------------------------------------------------------------------------

class ArtifactQualityItem(BaseModel):
    artifact_type: str
    status: str
    section_count: int
    quality_score: float
    grade: str


class ProjectVelocityOut(BaseModel):
    project_id: str
    project_name: str
    completion_pct: float
    overall_quality_score: float
    rating_badge: str
    complexity_index: float
    complexity_level: str
    total_sections: int
    total_words: int
    artifact_breakdown: List[ArtifactQualityItem]
    is_scaffold_ready: bool


# ---------------------------------------------------------------------------
# Bruno API Collection Generator Schemas
# ---------------------------------------------------------------------------

class BrunoRequestItem(BaseModel):
    name: str
    method: str
    path: str
    folder: str
    seq: int
    sample_body: Dict[str, Any]
    file_path: str


class BrunoCollectionOut(BaseModel):
    project_id: str
    project_name: str
    collection_name: str
    slug: str
    requests_count: int
    folders_count: int
    environments: List[str]
    cli_command: str = "bru run --env local"
    files_count: int
    files: Dict[str, str]
    requests: List[BrunoRequestItem]



