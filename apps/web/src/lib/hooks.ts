"use client";

import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch, deleteJson, patchJson, postJson } from "./api";
import type {
  AdminDownloads,
  AdminLogs,
  AdminOverview,
  AdminUser,
  AdminUsers,
  AnalysisIndex,
  AnalysisJob,
  AnalysisList,
  AnalysisResult,
  AOI,
  DownloadFile,
  DownloadJob,
  DownloadList,
  GeoJSONGeometry,
  HealthCheck,
  Provider,
  PublicCatalog,
  Scene,
  SearchRequest,
  SearchResponse,
  StorageUsage,
  UsagePoint,
} from "./types";

export const catalogQuery = () => ({
  queryKey: ["public-catalog"],
  queryFn: () => apiFetch<PublicCatalog>("/public/catalog"),
  staleTime: 5 * 60_000,
});

export const layersQuery = () => ({
  queryKey: ["gibs-layers"],
  queryFn: () =>
    apiFetch<{
      layers: Array<{
        id: string;
        name: string;
        layer: string;
        format: string;
        attribution: string;
        template: string;
        date: string;
      }>;
    }>("/visualization/layers"),
  staleTime: 10 * 60_000,
});

export function usePublicCatalog() {
  return useQuery(catalogQuery());
}

export function useGibsLayers() {
  return useQuery(layersQuery());
}

export function useSearch() {
  return useMutation({
    mutationFn: (payload: SearchRequest) => postJson<SearchResponse>("/scenes/search", payload),
  });
}

export function useScene(id: string) {
  return useQuery({
    queryKey: ["scene", id],
    queryFn: () => apiFetch<Scene>(`/scenes/${encodeURIComponent(id)}`),
    enabled: Boolean(id),
    retry: false,
  });
}

export function useProviders() {
  return useQuery({
    queryKey: ["providers"],
    queryFn: () => apiFetch<Provider[]>("/providers"),
  });
}

export function useAois() {
  return useQuery({
    queryKey: ["aois"],
    queryFn: () => apiFetch<AOI[]>("/aois"),
  });
}

export function useCreateAoi() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: { name: string; geometry: GeoJSONGeometry }) =>
      postJson<AOI>("/aois", payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["aois"] }),
  });
}

export function useDeleteAoi() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteJson(`/aois/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["aois"] }),
  });
}

export function useRenameAoi() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) =>
      patchJson<AOI>(`/aois/${id}`, { name }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["aois"] }),
  });
}

export function useDownloads(status?: string) {
  const suffix = status ? `?status=${encodeURIComponent(status)}` : "";
  return useQuery({
    queryKey: ["downloads", status ?? "all"],
    queryFn: () => apiFetch<DownloadList>(`/downloads${suffix}`),
    refetchInterval: (query) => {
      const items = query.state.data?.items ?? [];
      return items.some((item) => ["queued", "downloading", "processing", "uploading"].includes(item.status))
        ? 2000
        : false;
    },
  });
}

export function useCreateDownload() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: {
      scene_id: string;
      asset_key: string;
      output_type?: "original" | "clipped_geotiff" | "rendered_png";
      aoi_geometry?: GeoJSONGeometry | null;
    }) => postJson<DownloadJob>("/downloads", payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["downloads"] }),
  });
}

export function useDownloadActions() {
  const queryClient = useQueryClient();
  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["downloads"] });
  return {
    cancel: useMutation({
      mutationFn: (id: string) => postJson<DownloadJob>(`/downloads/${id}/cancel`, {}),
      onSuccess: invalidate,
    }),
    retry: useMutation({
      mutationFn: (id: string) => postJson<DownloadJob>(`/downloads/${id}/retry`, {}),
      onSuccess: invalidate,
    }),
    remove: useMutation({
      mutationFn: (id: string) => deleteJson(`/downloads/${id}`),
      onSuccess: invalidate,
    }),
    file: useMutation({
      mutationFn: (id: string) => apiFetch<DownloadFile>(`/downloads/${id}/file`),
    }),
  };
}

export function useIndices() {
  return useQuery({
    queryKey: ["analysis-indices"],
    queryFn: () => apiFetch<AnalysisIndex[]>("/analysis/indices"),
    staleTime: Infinity,
  });
}

export function useAnalysisJobs(status?: string) {
  const suffix = status ? `?status=${encodeURIComponent(status)}` : "";
  return useQuery({
    queryKey: ["analysis", status ?? "all"],
    queryFn: () => apiFetch<AnalysisList>(`/analysis/jobs${suffix}`),
    placeholderData: keepPreviousData,
    refetchInterval: (query) => {
      const items = query.state.data?.items ?? [];
      return items.some((item) => ["queued", "processing"].includes(item.status)) ? 2000 : false;
    },
  });
}

export function useCreateAnalysis() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: {
      scene_id: string;
      index_name: string;
      aoi_geometry?: GeoJSONGeometry | null;
    }) => postJson<AnalysisJob>("/analysis/jobs", payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["analysis"] }),
  });
}

export function useAnalysisResult(jobId: string | null) {
  return useQuery({
    queryKey: ["analysis-result", jobId],
    queryFn: () => apiFetch<AnalysisResult>(`/analysis/jobs/${jobId}/result`),
    enabled: Boolean(jobId),
    retry: false,
  });
}

export function useCancelAnalysis() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => postJson<AnalysisJob>(`/analysis/jobs/${id}/cancel`, {}),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["analysis"] }),
  });
}

export function useProviderHealth() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (providerId: string) =>
      apiFetch<HealthCheck>(`/providers/${encodeURIComponent(providerId)}/health`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["providers"] });
      queryClient.invalidateQueries({ queryKey: ["public-catalog"] });
      queryClient.invalidateQueries({ queryKey: ["admin-overview"] });
    },
  });
}

export function useAdminOverview() {
  return useQuery({
    queryKey: ["admin-overview"],
    queryFn: () => apiFetch<AdminOverview>("/admin/overview"),
  });
}

export function useAdminUsers(search: string) {
  const suffix = search ? `?search=${encodeURIComponent(search)}` : "";
  return useQuery({
    queryKey: ["admin-users", search],
    queryFn: () => apiFetch<AdminUsers>(`/admin/users${suffix}`),
    placeholderData: keepPreviousData,
  });
}

export function useAdminUserUpdate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: { is_active?: boolean; roles?: string[] } }) =>
      patchJson<AdminUser>(`/admin/users/${id}`, body),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });
}

export function useAdminProviders() {
  return useQuery({
    queryKey: ["admin-providers"],
    queryFn: () => apiFetch<Provider[]>("/admin/providers"),
  });
}

export function useAdminProviderUpdate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, enabled }: { id: string; enabled: boolean }) =>
      patchJson<Provider>(`/admin/providers/${encodeURIComponent(id)}`, { enabled }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-providers"] });
      queryClient.invalidateQueries({ queryKey: ["providers"] });
      queryClient.invalidateQueries({ queryKey: ["public-catalog"] });
      queryClient.invalidateQueries({ queryKey: ["admin-overview"] });
    },
  });
}

export function useAdminDownloads(status?: string) {
  const suffix = status ? `?status=${encodeURIComponent(status)}` : "";
  return useQuery({
    queryKey: ["admin-downloads", status ?? "all"],
    queryFn: () => apiFetch<AdminDownloads>(`/admin/downloads${suffix}`),
    placeholderData: keepPreviousData,
  });
}

export function useAdminStorage() {
  return useQuery({
    queryKey: ["admin-storage"],
    queryFn: () => apiFetch<StorageUsage>("/admin/storage"),
  });
}

export function useAdminUsage(days: number) {
  return useQuery({
    queryKey: ["admin-usage", days],
    queryFn: () => apiFetch<UsagePoint[]>(`/admin/usage?days=${days}`),
  });
}

export function useAdminLogs(action: string) {
  const suffix = action ? `?action=${encodeURIComponent(action)}` : "";
  return useQuery({
    queryKey: ["admin-logs", action],
    queryFn: () => apiFetch<AdminLogs>(`/admin/logs${suffix}`),
    placeholderData: keepPreviousData,
  });
}
