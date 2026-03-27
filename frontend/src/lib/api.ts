import type {
  AdminChangeSet,
  AdminFactBatchStatusPayload,
  AdminFactBatchStatusSummary,
  AdminRelationBatchStatusPayload,
  AdminRelationBatchStatusSummary,
  AdminSourceCaptureEnqueueSummary,
  AdminSourceExpandAnnouncementListEnqueueSummary,
  AdminSourceExtractFactsEnqueueSummary,
  AdminSourceExtractTermsEnqueueSummary,
  AdminTaskExecutionSummary,
  AdminTermBatchStatusPayload,
  AdminTermBatchStatusSummary,
  AdminReviewLog,
  AdminTaskRun,
  Project,
  ProjectPayload,
  SeedPayload,
  SeedTarget,
  StandardTerm,
  RelationResult,
  SourcePayload,
  SourceSnapshot,
  TenureFact,
  TimelineResult,
  WorkspacePersonDetail,
} from "../types/workspace";

const API_BASE = "/api/workspace";
const ADMIN_API_BASE = "/api/admin";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `request failed: ${response.status}`);
  }

  return (await response.json()) as T;
}

export async function listProjects(): Promise<Project[]> {
  const response = await request<{ items: Project[] }>(`${API_BASE}/projects`);
  return response.items;
}

export async function createProject(payload: ProjectPayload): Promise<Project> {
  return request<Project>(`${API_BASE}/projects`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateProject(
  id: number,
  payload: Partial<ProjectPayload>,
): Promise<Project> {
  return request<Project>(`${API_BASE}/projects/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function listSeeds(projectId?: number): Promise<SeedTarget[]> {
  const url = new URL(`${API_BASE}/seeds`, window.location.origin);
  if (projectId) {
    url.searchParams.set("project_id", String(projectId));
  }
  const response = await request<{ items: SeedTarget[] }>(url.pathname + url.search);
  return response.items;
}

export async function createSeed(payload: SeedPayload): Promise<SeedTarget> {
  return request<SeedTarget>(`${API_BASE}/seeds`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateSeed(
  id: number,
  payload: Partial<SeedPayload>,
): Promise<SeedTarget> {
  return request<SeedTarget>(`${API_BASE}/seeds/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function listSources(seedTargetId?: number): Promise<SourceSnapshot[]> {
  const url = new URL(`${API_BASE}/sources`, window.location.origin);
  if (seedTargetId) {
    url.searchParams.set("seed_target_id", String(seedTargetId));
  }
  const response = await request<{ items: SourceSnapshot[] }>(url.pathname + url.search);
  return response.items;
}

export async function createSource(payload: SourcePayload): Promise<SourceSnapshot> {
  return request<SourceSnapshot>(`${API_BASE}/sources`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateSource(
  id: number,
  payload: Partial<SourcePayload>,
): Promise<SourceSnapshot> {
  return request<SourceSnapshot>(`${API_BASE}/sources/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function listTerms(filters?: {
  sampleId?: string;
  termType?: string;
}): Promise<StandardTerm[]> {
  const url = new URL(`${API_BASE}/terms`, window.location.origin);
  if (filters?.sampleId) {
    url.searchParams.set("sample_id", filters.sampleId);
  }
  if (filters?.termType) {
    url.searchParams.set("term_type", filters.termType);
  }
  const response = await request<{ items: StandardTerm[] }>(url.pathname + url.search);
  return response.items;
}

export async function listTenureFacts(filters?: {
  sampleId?: string;
  personName?: string;
  organizationName?: string;
}): Promise<TenureFact[]> {
  const url = new URL(`${API_BASE}/tenure-facts`, window.location.origin);
  if (filters?.sampleId) {
    url.searchParams.set("sample_id", filters.sampleId);
  }
  if (filters?.personName) {
    url.searchParams.set("person_name", filters.personName);
  }
  if (filters?.organizationName) {
    url.searchParams.set("organization_name", filters.organizationName);
  }
  const response = await request<{ items: TenureFact[] }>(url.pathname + url.search);
  return response.items;
}

export async function listRelations(filters?: {
  sampleId?: string;
  relationType?: string;
  personName?: string;
}): Promise<RelationResult[]> {
  const url = new URL(`${API_BASE}/relations`, window.location.origin);
  if (filters?.sampleId) {
    url.searchParams.set("sample_id", filters.sampleId);
  }
  if (filters?.relationType) {
    url.searchParams.set("relation_type", filters.relationType);
  }
  if (filters?.personName) {
    url.searchParams.set("person_name", filters.personName);
  }
  const response = await request<{ items: RelationResult[] }>(url.pathname + url.search);
  return response.items;
}

export async function listTimelineResults(filters?: {
  sampleId?: string;
  subjectName?: string;
}): Promise<TimelineResult[]> {
  const url = new URL(`${API_BASE}/timeline-results`, window.location.origin);
  if (filters?.sampleId) {
    url.searchParams.set("sample_id", filters.sampleId);
  }
  if (filters?.subjectName) {
    url.searchParams.set("subject_name", filters.subjectName);
  }
  const response = await request<{ items: TimelineResult[] }>(url.pathname + url.search);
  return response.items;
}

export async function getPersonWorkspace(seedId: number): Promise<WorkspacePersonDetail> {
  return request<WorkspacePersonDetail>(`${API_BASE}/persons/${seedId}`);
}

export async function listAdminTasks(): Promise<AdminTaskRun[]> {
  const response = await request<{ items: AdminTaskRun[] }>(`${ADMIN_API_BASE}/tasks`);
  return response.items;
}

export async function runPendingAdminTasks(limit = 10): Promise<AdminTaskExecutionSummary> {
  return request<AdminTaskExecutionSummary>(`${ADMIN_API_BASE}/tasks/run-pending?limit=${limit}`, {
    method: "POST",
  });
}

export async function listAdminChangeSets(): Promise<AdminChangeSet[]> {
  const response = await request<{ items: AdminChangeSet[] }>(
    `${ADMIN_API_BASE}/change-sets`,
  );
  return response.items;
}

export async function listAdminReviewLogs(): Promise<AdminReviewLog[]> {
  const response = await request<{ items: AdminReviewLog[] }>(
    `${ADMIN_API_BASE}/review-logs`,
  );
  return response.items;
}

export async function batchUpdateAdminRelationStatus(
  payload: AdminRelationBatchStatusPayload,
): Promise<AdminRelationBatchStatusSummary> {
  return request<AdminRelationBatchStatusSummary>(`${ADMIN_API_BASE}/relations/batch-status`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function enqueueAdminSourceCapture(
  sourceId: number,
): Promise<AdminSourceCaptureEnqueueSummary> {
  return request<AdminSourceCaptureEnqueueSummary>(
    `${ADMIN_API_BASE}/sources/${sourceId}/enqueue-capture`,
    {
      method: "POST",
    },
  );
}

export async function batchUpdateAdminTermStatus(
  payload: AdminTermBatchStatusPayload,
): Promise<AdminTermBatchStatusSummary> {
  return request<AdminTermBatchStatusSummary>(`${ADMIN_API_BASE}/terms/batch-status`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function batchUpdateAdminFactStatus(
  payload: AdminFactBatchStatusPayload,
): Promise<AdminFactBatchStatusSummary> {
  return request<AdminFactBatchStatusSummary>(`${ADMIN_API_BASE}/facts/batch-status`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function enqueueAdminSourceExtractTerms(
  sourceId: number,
): Promise<AdminSourceExtractTermsEnqueueSummary> {
  return request<AdminSourceExtractTermsEnqueueSummary>(
    `${ADMIN_API_BASE}/sources/${sourceId}/enqueue-extract-terms`,
    {
      method: "POST",
    },
  );
}

export async function enqueueAdminSourceExtractFacts(
  sourceId: number,
): Promise<AdminSourceExtractFactsEnqueueSummary> {
  return request<AdminSourceExtractFactsEnqueueSummary>(
    `${ADMIN_API_BASE}/sources/${sourceId}/enqueue-extract-facts`,
    {
      method: "POST",
    },
  );
}

export async function enqueueAdminSourceExpandAnnouncementList(
  sourceId: number,
): Promise<AdminSourceExpandAnnouncementListEnqueueSummary> {
  return request<AdminSourceExpandAnnouncementListEnqueueSummary>(
    `${ADMIN_API_BASE}/sources/${sourceId}/enqueue-expand-announcement-list`,
    {
      method: "POST",
    },
  );
}
