"use client";

import { Crosshair, RotateCcw, Search } from "lucide-react";
import { useMemo, useState } from "react";
import { Alert, Badge, Button, EmptyState, Field, Input, Select, Spinner } from "@/components/ui";
import { SecondaryButton } from "@/components/orbita/primitives";
import { MapCanvas } from "@/components/workspace/map-canvas";
import { LayerManager } from "@/components/workspace/layer-manager";
import { SceneCard } from "@/components/workspace/scene-card";
import { useGibsLayers, useProviders, useSearch } from "@/lib/hooks";
import { errorMessage } from "@/lib/api";
import { bboxFromGeometry, daysAgo, parseBbox, todayIso } from "@/lib/utils";
import type { GeoJSONGeometry, Scene } from "@/lib/types";

interface FilterState {
  bboxText: string;
  dateFrom: string;
  dateTo: string;
  providers: string[];
  maxCloud: string;
  maxGsd: string;
  limit: number;
}

function initialFilters(): FilterState {
  return {
    bboxText: "-10.5,35.5,10.5,44.5",
    dateFrom: daysAgo(30),
    dateTo: todayIso(),
    providers: [],
    maxCloud: "",
    maxGsd: "",
    limit: 20,
  };
}

export default function ExplorerPage() {
  const [filters, setFilters] = useState<FilterState>(initialFilters);
  const [aoi, setAoi] = useState<GeoJSONGeometry | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [activeLayers, setActiveLayers] = useState<string[]>([]);
  const search = useSearch();
  const providers = useProviders();
  const layers = useGibsLayers();

  const searchable = useMemo(
    () => (providers.data ?? []).filter((p) => p.enabled && p.capabilities.search),
    [providers.data],
  );

  const scenes: Scene[] = search.data?.scenes ?? [];
  const focusBounds = aoi ? bboxFromGeometry(aoi) : search.data ? null : parseBbox(filters.bboxText);
  const mapLayers = (layers.data?.layers ?? []).map((layer) => ({
    id: layer.id,
    name: layer.name,
    template: layer.template.replace("{date}", layer.date),
  }));

  function runSearch() {
    const bbox = aoi ? bboxFromGeometry(aoi) : parseBbox(filters.bboxText);
    if (!bbox) return;
    search.mutate({
      bbox,
      intersects: aoi,
      date_from: filters.dateFrom ? new Date(`${filters.dateFrom}T00:00:00Z`).toISOString() : null,
      date_to: filters.dateTo ? new Date(`${filters.dateTo}T23:59:59Z`).toISOString() : null,
      providers: filters.providers,
      max_cloud_cover: filters.maxCloud === "" ? null : Number(filters.maxCloud),
      max_gsd: filters.maxGsd === "" ? null : Number(filters.maxGsd),
      limit: filters.limit,
    });
  }

  function toggleProvider(id: string) {
    setFilters((current) => ({
      ...current,
      providers: current.providers.includes(id)
        ? current.providers.filter((value) => value !== id)
        : [...current.providers, id],
    }));
  }

  function resetAll() {
    setFilters(initialFilters());
    setAoi(null);
    setSelectedId(null);
    search.reset();
  }

  const bboxValid = Boolean(aoi) || parseBbox(filters.bboxText) !== null;

  return (
    <div className="grid gap-3 xl:h-[calc(100vh-7rem)] xl:grid-cols-[280px_minmax(0,1fr)_330px]">
      <aside className="space-y-3 xl:overflow-y-auto xl:pr-1 scroll-thin xl:border-r xl:border-line/60" aria-label="Search filters">
        <form
          className="panel p-3"
          onSubmit={(event) => {
            event.preventDefault();
            runSearch();
          }}
        >
          <h2 className="micro mb-3 text-fg-2">Search parameters</h2>
          <div className="space-y-3">
            <Field
              label="Bounding box"
              htmlFor="bbox"
              hint={aoi ? "Drawn AOI on the map takes precedence." : "west, south, east, north (EPSG:4326)"}
            >
              <Input
                id="bbox"
                value={filters.bboxText}
                onChange={(event) => setFilters((c) => ({ ...c, bboxText: event.target.value }))}
                className={bboxValid ? undefined : "border-danger"}
              />
            </Field>
            <div className="grid grid-cols-2 gap-2">
              <Field label="From" htmlFor="date_from">
                <Input
                  id="date_from"
                  type="date"
                  value={filters.dateFrom}
                  onChange={(event) => setFilters((c) => ({ ...c, dateFrom: event.target.value }))}
                />
              </Field>
              <Field label="To" htmlFor="date_to">
                <Input
                  id="date_to"
                  type="date"
                  value={filters.dateTo}
                  onChange={(event) => setFilters((c) => ({ ...c, dateTo: event.target.value }))}
                />
              </Field>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <Field label="Max cloud %" htmlFor="max_cloud">
                <Input
                  id="max_cloud"
                  type="number"
                  min={0}
                  max={100}
                  placeholder="any"
                  value={filters.maxCloud}
                  onChange={(event) => setFilters((c) => ({ ...c, maxCloud: event.target.value }))}
                />
              </Field>
              <Field label="Max GSD (m)" htmlFor="max_gsd">
                <Input
                  id="max_gsd"
                  type="number"
                  min={0}
                  step="0.5"
                  placeholder="any"
                  value={filters.maxGsd}
                  onChange={(event) => setFilters((c) => ({ ...c, maxGsd: event.target.value }))}
                />
              </Field>
            </div>
            <Field label="Results per provider" htmlFor="limit">
              <Select
                id="limit"
                value={filters.limit}
                onChange={(event) => setFilters((c) => ({ ...c, limit: Number(event.target.value) }))}
              >
                {[10, 20, 30, 50].map((value) => (
                  <option key={value} value={value}>
                    {value}
                  </option>
                ))}
              </Select>
            </Field>
          </div>

          <fieldset className="mt-3 border-t border-line/70 pt-3">
            <legend className="label">Providers</legend>
            {providers.isPending ? (
              <p className="text-xs text-fg-2">Loading providers…</p>
            ) : searchable.length === 0 ? (
              <p className="text-xs text-fg-2">No searchable provider is currently enabled.</p>
            ) : (
              <ul className="space-y-1">
                {searchable.map((provider) => (
                  <li key={provider.id}>
                    <label className="flex cursor-pointer items-start gap-2 text-[0.8125rem]" title={provider.name}>
                      <input
                        type="checkbox"
                        className="mt-0.5 accent-[var(--orbita-text)]"
                        checked={filters.providers.includes(provider.id)}
                        onChange={() => toggleProvider(provider.id)}
                      />
                      <span className="min-w-0 flex-1 text-fg-2">
                        <span className="block truncate">{provider.name}</span>
                        {!provider.capabilities.download ? (
                          <span className="micro text-warning">no direct download</span>
                        ) : null}
                      </span>
                    </label>
                  </li>
                ))}
              </ul>
            )}
            <p className="mt-2 text-xs text-fg-2">Empty selection queries every enabled provider that supports search.</p>
          </fieldset>

          <div className="mt-3 flex gap-2 border-t border-line/70 pt-3">
            <Button type="submit" disabled={search.isPending || !bboxValid} className="flex-1">
              {search.isPending ? <Spinner /> : <Search size={14} aria-hidden="true" />}
              {search.isPending ? "Searching…" : "Search scenes"}
            </Button>
            <SecondaryButton onClick={resetAll} aria-label="Reset filters and map" title="Reset filters">
              <RotateCcw size={14} aria-hidden="true" />
            </SecondaryButton>
          </div>

          {!bboxValid ? <Alert tone="warning">Enter a valid bbox or draw an AOI on the map.</Alert> : null}
          {aoi ? (
            <button type="button" className="btn btn-ghost btn-sm mt-2 w-full" onClick={() => setAoi(null)}>
              <Crosshair size={14} aria-hidden="true" /> Clear drawn AOI
            </button>
          ) : (
            <p className="mt-2 text-xs text-fg-2">
              Use “Draw AOI”, then drag a rectangle on the map. The polygon is sent as an intersects filter.
            </p>
          )}
        </form>

        <LayerManager
          layers={mapLayers}
          active={activeLayers}
          onToggle={(id) =>
            setActiveLayers((current) =>
              current.includes(id) ? current.filter((value) => value !== id) : [...current, id],
            )
          }
        />
      </aside>

      <section className="h-[420px] min-h-0 xl:h-auto" aria-label="Map">
        <MapCanvas
          scenes={scenes}
          selectedId={selectedId}
          onSelect={setSelectedId}
          aoi={aoi}
          onDrawAoi={(geometry) => {
            setAoi(geometry);
            setFilters((c) => ({ ...c, bboxText: (bboxFromGeometry(geometry) ?? []).join(", ") }));
          }}
          tileLayers={mapLayers}
          focusBounds={focusBounds}
          onReset={resetAll}
        />
      </section>

      <aside className="space-y-3 xl:overflow-y-auto xl:pl-1 scroll-thin xl:border-l xl:border-line/60" aria-label="Results">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line/70 pb-2">
          <h2 className="micro text-fg-2">
            Results {search.data ? <span className="text-fg">· {search.data.total}</span> : null}
          </h2>
          {search.data?.partial ? <Badge tone="warning">partial</Badge> : null}
        </div>

        {search.data ? (
          <ul className="flex flex-wrap gap-1">
            {search.data.provider_statuses.map((status) => (
              <li key={status.provider_id}>
                <Badge
                  tone={
                    status.status === "ok"
                      ? "success"
                      : status.status === "error"
                        ? "danger"
                        : status.status === "disabled"
                          ? "default"
                          : "warning"
                  }
                  title={status.error ?? undefined}
                >
                  {status.provider_id}: {status.status === "ok" ? status.count : status.status}
                </Badge>
              </li>
            ))}
          </ul>
        ) : null}

        {search.isPending ? (
          <div className="space-y-2">
            {[0, 1, 2].map((key) => (
              <div key={key} className="skeleton h-20 w-full" />
            ))}
          </div>
        ) : search.isError ? (
          <Alert tone="danger" title="Search failed">
            {errorMessage(search.error)}
          </Alert>
        ) : !search.data ? (
          <EmptyState title="No search yet" description="Run a search to list scenes from the selected providers." />
        ) : scenes.length === 0 ? (
          <EmptyState
            title="No scenes matched"
            description="Widen the date range or the cloud/GSD filters, or select more providers."
          />
        ) : (
          <ul className="space-y-1.5">
            {scenes.map((scene) => (
              <li key={scene.id}>
                <SceneCard scene={scene} selected={scene.id === selectedId} />
              </li>
            ))}
          </ul>
        )}

        {search.data?.provider_statuses.some((status) => status.error) ? (
          <details className="panel px-3 py-2 text-xs">
            <summary className="cursor-pointer font-mono text-[0.6875rem] tracking-[0.12em] text-fg-2 uppercase">
              Provider notes
            </summary>
            <ul className="mt-2 space-y-1 text-fg-2">
              {search.data.provider_statuses
                .filter((status) => status.error)
                .map((status) => (
                  <li key={status.provider_id}>
                    <span className="font-medium text-fg">{status.provider_name}:</span> {status.error}
                  </li>
                ))}
            </ul>
          </details>
        ) : null}
      </aside>
    </div>
  );
}
