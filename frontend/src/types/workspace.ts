export type Project = {
  id: number;
  name: string;
  slug: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type SeedTarget = {
  id: number;
  project_id: number;
  target_type: string;
  display_name: string;
  level: string;
  status: string;
  needs_recompute: boolean;
  created_at: string;
  updated_at: string;
};

export type SourceSnapshot = {
  id: number;
  seed_target_id: number | null;
  source_url: string;
  published_at: string | null;
  captured_at: string | null;
  storage_path: string | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type WorkspacePersonSeed = {
  id: number;
  project_id: number;
  sample_id: string | null;
  target_type: string;
  display_name: string;
  level: string;
  status: string;
  needs_recompute: boolean;
  created_at: string;
  updated_at: string;
};

export type WorkspacePersonRecord = {
  id: number;
  sample_id: string | null;
  external_key: string | null;
  display_name: string;
  source_name: string;
  created_at: string;
  updated_at: string;
};

export type WorkspacePersonTermSummary = {
  position_terms: string[];
  organization_terms: string[];
};

export type EvidenceSource = {
  source_ref: string;
  source_url: string;
  published_at: string | null;
  status: string;
};

export type TimelineItem = {
  organization_name: string | null;
  position_name: string | null;
  start_date: string | null;
  end_date: string | null;
  date_granularity: string;
  time_text_raw: string | null;
  evidence_sources: EvidenceSource[];
};

export type RelationResult = {
  id: number;
  sample_id: string | null;
  external_key: string | null;
  relation_type: string;
  source_entity_type: string;
  source_entity_id: number | null;
  source_name: string | null;
  target_entity_type: string;
  target_entity_id: number | null;
  target_name: string | null;
  effective_start_date: string | null;
  effective_end_date: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  counterpart_name?: string | null;
  direction?: string | null;
};

export type TimelineResult = {
  id: number;
  sample_id: string | null;
  external_key: string | null;
  subject_type: string;
  subject_id: number | null;
  subject_name: string | null;
  organization_id: number | null;
  organization_name: string | null;
  title_term_id: number | null;
  position_name: string | null;
  event_type: string;
  event_date: string | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type WorkspacePersonDetail = {
  seed: WorkspacePersonSeed;
  person: WorkspacePersonRecord | null;
  tenure_facts: TenureFact[];
  timeline_items: TimelineItem[];
  timeline_results: TimelineResult[];
  relations: RelationResult[];
  sources: SourceSnapshot[];
  term_summary: WorkspacePersonTermSummary;
};

export type StandardTerm = {
  id: number;
  sample_id: string | null;
  external_key: string | null;
  term_type: string;
  canonical_name: string;
  raw_name: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type TenureFact = {
  id: number;
  sample_id: string | null;
  external_key: string | null;
  person_id: number | null;
  person_name: string | null;
  organization_id: number | null;
  organization_name: string | null;
  title_term_id: number | null;
  position_name: string | null;
  start_date: string | null;
  end_date: string | null;
  date_granularity: string;
  time_text_raw: string | null;
  status: string;
  evidence_sources: EvidenceSource[];
  created_at: string;
  updated_at: string;
};

export type ProjectPayload = {
  name: string;
  slug: string;
  status: string;
};

export type SeedPayload = {
  project_id: number;
  target_type: string;
  display_name: string;
  level: string;
  status: string;
};

export type SourcePayload = {
  seed_target_id: number;
  source_url: string;
  published_at?: string | null;
  storage_path?: string | null;
  status: string;
};

export type AdminTaskRun = {
  id: number;
  task_type: string;
  status: string;
  payload_json: string | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
};

export type AdminChangeSet = {
  id: number;
  name: string;
  status: string;
  summary: string | null;
  created_at: string;
  updated_at: string;
};

export type AdminReviewLog = {
  id: number;
  change_set_id: number | null;
  entity_type: string;
  entity_id: number;
  action: string;
  reason: string | null;
  created_at: string;
  updated_at: string;
};

export type AdminTaskExecutionSummary = {
  processed: number;
  completed: number;
  failed: number;
};

export type AdminRelationBatchStatusPayload = {
  ids: number[];
  status: string;
  reason?: string | null;
};

export type AdminRelationBatchStatusSummary = {
  change_set_id: number | null;
  matched: number;
  updated: number;
  status: string;
};

export type AdminTermBatchStatusPayload = {
  ids: number[];
  status: string;
  reason?: string | null;
};

export type AdminTermBatchStatusSummary = {
  change_set_id: number | null;
  matched: number;
  updated: number;
  status: string;
};

export type AdminFactBatchStatusPayload = {
  ids: number[];
  status: string;
  reason?: string | null;
};

export type AdminFactBatchStatusSummary = {
  change_set_id: number | null;
  matched: number;
  updated: number;
  status: string;
};

export type AdminSourceCaptureEnqueueSummary = {
  change_set_id: number | null;
  task_id: number;
  source_id: number;
  task_type: string;
  status: string;
};

export type AdminSourceExtractTermsEnqueueSummary = {
  change_set_id: number | null;
  task_id: number;
  source_id: number;
  task_type: string;
  status: string;
};

export type AdminSourceExtractFactsEnqueueSummary = {
  change_set_id: number | null;
  task_id: number;
  source_id: number;
  task_type: string;
  status: string;
};

export type AdminSourceExpandAnnouncementListEnqueueSummary = {
  change_set_id: number | null;
  task_id: number;
  source_id: number;
  task_type: string;
  status: string;
};
