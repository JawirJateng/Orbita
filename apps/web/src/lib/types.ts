export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
  created_at: string;
}

export interface AuthResponse {
  user: User;
}

export interface ProviderCapabilities {
  search: boolean;
  item_detail: boolean;
  preview: boolean;
  download: boolean;
  tiles: boolean;
  requires_auth_for_download: boolean;
  notes: string | null;
}

export interface Collection {
  id: string;
  provider_id: string;
  external_id: string;
  title: string;
  description: string | null;
  mission_id: string | null;
  mission_name: string | null;
  sensor_id: string | null;
  sensor_name: string | null;
  platform_type: string;
  data_family: string;
  gsd: number | null;
  license: string | null;
  processing_level: string | null;
  enabled: boolean;
}

export interface Provider {
  id: string;
  name: string;
  kind: string;
  homepage_url: string;
  docs_url: string;
  description: string;
  enabled: boolean;
  capabilities: ProviderCapabilities;
  last_status: string;
  last_checked_at: string | null;
  collections: Collection[];
}

export interface Mission {
  id: string;
  name: string;
  agency: string | null;
  data_family: string;
  description: string | null;
}

export interface Sensor {
  id: string;
  name: string;
  description: string | null;
}

export interface PublicCatalog {
  providers: Provider[];
  missions: Mission[];
  sensors: Sensor[];
}

export interface Asset {
  key: string;
  title: string;
  media_type: string;
  roles: string[];
  href: string;
  gsd: number | null;
  bands: string[];
  scale: number | null;
  offset: number | null;
  nodata: number | null;
  access: "public" | "requires_auth" | "unavailable";
  download_supported: boolean;
}

export interface ItemCapabilities {
  preview: boolean;
  download: boolean;
  analysis: boolean;
  requires_auth_for_download: boolean;
}

export interface Scene {
  id: string;
  provider_id: string;
  provider_name: string;
  provider_item_id: string;
  collection_id: string;
  collection_title: string | null;
  mission_id: string | null;
  mission_name: string | null;
  sensor_id: string | null;
  sensor_name: string | null;
  platform_type: string;
  platform: string | null;
  data_family: string;
  datetime: string | null;
  geometry: GeoJSONGeometry | null;
  bbox: number[] | null;
  gsd: number | null;
  cloud_cover: number | null;
  processing_level: string | null;
  license: string | null;
  preview_url: string | null;
  assets: Asset[];
  available_indices: string[];
  item_capabilities: ItemCapabilities;
  source_metadata: Record<string, unknown>;
}

export interface ProviderStatus {
  provider_id: string;
  provider_name: string;
  status: "ok" | "error" | "disabled" | "unsupported";
  count: number;
  error: string | null;
  next_token: string | null;
}

export interface SearchRequest {
  bbox?: [number, number, number, number] | null;
  intersects?: GeoJSONGeometry | null;
  date_from?: string | null;
  date_to?: string | null;
  providers?: string[];
  collections?: string[];
  max_cloud_cover?: number | null;
  max_gsd?: number | null;
  limit?: number;
}

export interface SearchResponse {
  scenes: Scene[];
  total: number;
  provider_statuses: ProviderStatus[];
  partial: boolean;
  date_from: string;
  date_to: string;
  generated_at: string;
}

export interface GeoJSONGeometry {
  type: string;
  coordinates: unknown;
}

export interface AOI {
  id: string;
  name: string;
  geometry: GeoJSONGeometry;
  bbox: number[];
  area_km2: number;
  created_at: string;
  updated_at: string;
}

export type JobStatus =
  | "queued"
  | "downloading"
  | "processing"
  | "uploading"
  | "completed"
  | "failed"
  | "cancelled"
  | "expired";

export interface DownloadJob {
  id: string;
  scene_id: string;
  provider_id: string;
  collection_id: string;
  provider_item_id: string;
  asset_key: string;
  output_type: "original" | "clipped_geotiff" | "rendered_png";
  output_format: string;
  status: JobStatus;
  progress: number;
  error_code: string | null;
  error_message: string | null;
  file_name: string | null;
  file_size: number | null;
  content_type: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  expires_at: string | null;
}

export interface DownloadEvent {
  id: string;
  status: string;
  message: string | null;
  created_at: string;
}

export interface DownloadList {
  items: DownloadJob[];
  total: number;
  page: number;
  page_size: number;
}

export interface DownloadFile {
  url: string;
  file_name: string;
  file_size: number | null;
  expires_at: string;
}

export interface AnalysisIndex {
  name: string;
  label: string;
  description: string;
  formula: string;
  bands: string[];
}

export interface AnalysisJob {
  id: string;
  scene_id: string;
  provider_id: string;
  collection_id: string;
  provider_item_id: string;
  index_name: string;
  status: JobStatus;
  progress: number;
  error_code: string | null;
  error_message: string | null;
  statistics: Record<string, number> | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  expires_at: string | null;
}

export interface AnalysisList {
  items: AnalysisJob[];
  total: number;
  page: number;
  page_size: number;
}

export interface AnalysisResult {
  result_url: string;
  preview_url: string;
  expires_at: string;
  statistics: Record<string, number> | null;
}

export interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
  created_at: string;
}

export interface AdminUsers {
  items: AdminUser[];
  total: number;
  page: number;
  page_size: number;
}

export interface AdminDownload {
  id: string;
  user_id: string;
  scene_id: string;
  provider_id: string;
  output_type: string;
  status: string;
  progress: number;
  file_size: number | null;
  error_code: string | null;
  created_at: string;
  completed_at: string | null;
}

export interface AdminDownloads {
  items: AdminDownload[];
  total: number;
  page: number;
  page_size: number;
}

export interface AuditLog {
  id: string;
  actor_id: string | null;
  action: string;
  target_type: string | null;
  target_id: string | null;
  detail: Record<string, unknown> | null;
  ip_address: string | null;
  created_at: string;
}

export interface AdminLogs {
  items: AuditLog[];
  total: number;
  page: number;
  page_size: number;
}

export interface StorageUsage {
  backend: string;
  stored_downloads: number;
  stored_download_bytes: number;
  stored_analysis: number;
  stored_analysis_bytes: number;
  total_bytes: number;
}

export interface AdminOverview {
  counts: {
    users: number;
    active_users: number;
    downloads: number;
    downloads_today: number;
    analysis_jobs: number;
    analysis_today: number;
    providers_enabled: number;
    providers_configured: number;
  };
  storage: StorageUsage;
  providers: Array<{
    id: string;
    name: string;
    enabled: boolean;
    last_status: string;
    last_checked_at: string | null;
  }>;
}

export interface UsagePoint {
  day: string;
  downloads: number;
  analysis: number;
}

export interface HealthCheck {
  provider_id: string;
  status: string;
  latency_ms: number;
  detail: Record<string, unknown>;
  checked_at: string;
}
