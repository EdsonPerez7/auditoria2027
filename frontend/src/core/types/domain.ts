/** Contratos de Dominio compartidos sincronizados con el Backend y los Archivos SSOT. */

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  meta?: { total?: number };
  error?: { code: string; message: string };
}

export interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  role_code: string;
  role_name: string;
  is_active: boolean;
}

export interface LoginPayload {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: UserProfile;
}

export interface CatalogItem {
  code: string;
  name?: string;
  label?: string;
  description?: string;
  color_hex?: string;
  score?: number;
  weight?: number | null;
  min_score?: number;
  max_score?: number;
  sla_days?: number;
  action_guidance?: string;
  min_wazuh_level?: number;
  max_wazuh_level?: number;
  control_count?: number;
  display_order?: number;
}

export interface SystemCatalogs {
  roles: CatalogItem[];
  iso_themes: CatalogItem[];
  compliance_statuses: CatalogItem[];
  asset_types: CatalogItem[];
  asset_criticalities: CatalogItem[];
  likelihood_scales: CatalogItem[];
  impact_scales: CatalogItem[];
  risk_levels: CatalogItem[];
  risk_treatments: CatalogItem[];
  alert_severities: CatalogItem[];
}

export interface ThemeCompliance {
  theme_code: string;
  theme_name: string;
  total_controls: number;
  applicable_controls: number;
  evaluated_controls: number;
  compliant_controls: number;
  compliance_percentage: number;
}

export interface ComplianceSummary {
  total_controls: number;
  applicable_controls: number;
  evaluated_controls: number;
  overall_percentage: number;
  by_theme: ThemeCompliance[];
}

export interface ControlEvidence {
  id: number;
  title: string;
  description?: string | null;
  reference_url?: string | null;
  evidence_type: string;
  created_at: string;
}

export interface IsoControl {
  id: number;
  code: string;
  title: string;
  description: string;
  control_type: string;
  automatable_with_wazuh: boolean;
  theme: { code: string; name: string };
  status: { code: string; label: string; color_hex: string; weight: number | null } | null;
  notes?: string | null;
  justification_soa?: string | null;
  evidence_count: number;
  linked_wazuh_alerts_count: number;
  evidences?: ControlEvidence[];
}

export interface Asset {
  id: number;
  code: string;
  name: string;
  description?: string | null;
  asset_type: { code: string; name: string };
  criticality: { code: string; label: string; score: number; color_hex: string };
  hostname_or_ip?: string | null;
  environment: string;
  iso_controls: string[];
  created_at: string;
}

export interface RiskLevelScore {
  likelihood: number;
  impact: number;
  score: number;
  level_code: string;
  level_label: string;
  color_hex: string;
  sla_days?: number;
}

export interface RiskItem {
  id: number;
  code: string;
  title: string;
  threat_description: string;
  vulnerability_description: string;
  asset: { id: number; code: string; name: string; criticality: string };
  inherent: RiskLevelScore;
  residual: RiskLevelScore;
  treatment: { code: string; label: string };
  treatment_plan?: string | null;
  iso_controls: string[];
  created_at: string;
}

export interface HeatmapCell {
  likelihood: number;
  impact: number;
  score: number;
  level_code: string;
  level_label: string;
  color_hex: string;
  count: number;
  risks: Array<{ id: number; code: string; title: string; asset_name: string }>;
}

export interface RiskHeatmap {
  matrix_size: number;
  total_risks: number;
  cells: HeatmapCell[];
}

export interface WazuhScaPolicy {
  agent_name?: string;
  policy_id: string;
  name: string;
  total_checks: number;
  pass_count: number;
  fail_count: number;
  invalid_count?: number;
  score: number;
  end_scan?: string | null;
}

export interface WazuhAgent {
  id: number;
  wazuh_agent_id: string;
  name: string;
  ip?: string | null;
  os_name?: string | null;
  os_version?: string | null;
  os_arch?: string | null;
  wazuh_version?: string | null;
  status: string;
  last_keep_alive?: string | null;
  sca_policies: WazuhScaPolicy[];
}

export interface WazuhAlert {
  id: number;
  external_id: string;
  agent: { wazuh_agent_id: string; name: string; ip?: string | null };
  severity: { code: string; label: string; color_hex: string };
  rule_id: string;
  rule_level: number;
  rule_description: string;
  rule_groups: string[];
  mapped_iso_controls: Array<{ code: string; title: string }>;
  full_log?: string | null;
  event_timestamp: string;
  is_acknowledged: boolean;
}

export interface WazuhHealth {
  manager_api_ok: boolean;
  indexer_ok: boolean;
  indexer_status?: string | null;
}

export interface WazuhSyncResult {
  agents_synced: number;
  sca_policies_synced: number;
  alerts_fetched: number;
  new_alerts_ingested: number;
  iso_control_mappings_created: number;
}

export interface AiAnalysis {
  id: number;
  template_code: string;
  model_used: string;
  alert_id?: number | null;
  control_id?: number | null;
  response: Record<string, unknown>;
  tokens: { prompt: number; completion: number };
  created_at: string;
}

export interface DashboardData {
  compliance: ComplianceSummary;
  wazuh: {
    total_agents: number;
    active_agents: number;
    total_alerts: number;
    high_critical_alerts: number;
    average_sca_score: number;
    alerts_by_severity: Array<{ code: string; label: string; color_hex: string; count: number }>;
    sca_policies: WazuhScaPolicy[];
  };
  risks: {
    total_risks: number;
    high_critical_risks: number;
    by_level: Array<{ code: string; label: string; color_hex: string; count: number }>;
    heatmap: RiskHeatmap;
  };
}

export interface AuditReportRecord {
  id: number;
  title: string;
  compliance_percentage: number;
  total_alerts_snapshot: number;
  total_risks_snapshot: number;
  executive_summary: Record<string, unknown>;
  generated_by?: string | null;
  created_at: string;
}

export type NavSection = "dashboard" | "iso" | "wazuh" | "risks" | "reports";

