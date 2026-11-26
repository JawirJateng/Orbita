"use client";

import maplibregl, { type Map as MapLibreMap } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { useEffect, useRef, useState } from "react";
import type { GeoJSONGeometry, Scene } from "@/lib/types";
import { baseStyle } from "@/lib/map-style";

const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };

function footprintCollection(scenes: Scene[]): GeoJSON.FeatureCollection {
  return {
    type: "FeatureCollection",
    features: scenes
      .filter((scene) => scene.geometry)
      .map((scene) => ({
        type: "Feature" as const,
        properties: {
          id: scene.id,
          label: scene.mission_name ?? scene.collection_title ?? scene.collection_id,
        },
        geometry: scene.geometry as unknown as GeoJSON.Geometry,
      })),
  };
}

function aoiCollection(aoi: GeoJSONGeometry | null): GeoJSON.FeatureCollection {
  if (!aoi) return EMPTY;
  return {
    type: "FeatureCollection",
    features: [{ type: "Feature", properties: {}, geometry: aoi as unknown as GeoJSON.Geometry }],
  };
}

export interface ExplorerMapProps {
  scenes: Scene[];
  selectedId: string | null;
  onSelect: (sceneId: string) => void;
  aoi: GeoJSONGeometry | null;
  onDrawAoi: (geometry: GeoJSONGeometry) => void;
  tileLayers?: Array<{ id: string; template: string; name: string }>;
  focusBounds?: [number, number, number, number] | null;
}

export function ExplorerMap({
  scenes,
  selectedId,
  onSelect,
  aoi,
  onDrawAoi,
  tileLayers = [],
  focusBounds,
}: ExplorerMapProps) {
  const container = useRef<HTMLDivElement | null>(null);
  const map = useRef<MapLibreMap | null>(null);
  const [ready, setReady] = useState(false);
  const [drawing, setDrawing] = useState(false);
  const drawStart = useRef<[number, number] | null>(null);
  const [activeLayers, setActiveLayers] = useState<string[]>([]);
  const selectRef = useRef(onSelect);
  selectRef.current = onSelect;

  useEffect(() => {
    if (!container.current || map.current) return;
    const instance = new maplibregl.Map({
      container: container.current,
      style: baseStyle(),
      center: [8, 22],
      zoom: 1.6,
      minZoom: 0,
      maxZoom: 14,
      attributionControl: { compact: true },
    });
    instance.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    instance.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");

    instance.on("load", () => {
      instance.addSource("footprints", { type: "geojson", data: EMPTY });
      instance.addLayer({
        id: "footprint-fill",
        type: "fill",
        source: "footprints",
        paint: { "fill-color": "#22d3ee", "fill-opacity": 0.08 },
      });
      instance.addLayer({
        id: "footprint-line",
        type: "line",
        source: "footprints",
        paint: { "line-color": "#22d3ee", "line-width": 1, "line-opacity": 0.75 },
      });
      instance.addSource("selected", { type: "geojson", data: EMPTY });
      instance.addLayer({
        id: "selected-fill",
        type: "fill",
        source: "selected",
        paint: { "fill-color": "#3b82f6", "fill-opacity": 0.22 },
      });
      instance.addLayer({
        id: "selected-line",
        type: "line",
        source: "selected",
        paint: { "line-color": "#3b82f6", "line-width": 2.5 },
      });
      instance.addSource("aoi", { type: "geojson", data: EMPTY });
      instance.addLayer({
        id: "aoi-fill",
        type: "fill",
        source: "aoi",
        paint: { "fill-color": "#f59e0b", "fill-opacity": 0.14 },
      });
      instance.addLayer({
        id: "aoi-line",
        type: "line",
        source: "aoi",
        paint: { "line-color": "#f59e0b", "line-width": 2, "line-dasharray": [2, 1] },
      });
      instance.on("click", "footprint-fill", (event) => {
        const id = event.features?.[0]?.properties?.id;
        if (typeof id === "string") selectRef.current(id);
      });
      instance.on("mouseenter", "footprint-fill", () => {
        instance.getCanvas().style.cursor = "pointer";
      });
      instance.on("mouseleave", "footprint-fill", () => {
        instance.getCanvas().style.cursor = "";
      });
      setReady(true);
    });

    map.current = instance;
    return () => {
      instance.remove();
      map.current = null;
      setReady(false);
    };
  }, []);

  useEffect(() => {
    if (!ready || !map.current) return;
    const source = map.current.getSource("footprints") as maplibregl.GeoJSONSource | undefined;
    source?.setData(footprintCollection(scenes));
  }, [scenes, ready]);

  useEffect(() => {
    if (!ready || !map.current) return;
    const selected = scenes.find((scene) => scene.id === selectedId) ?? null;
    const source = map.current.getSource("selected") as maplibregl.GeoJSONSource | undefined;
    source?.setData(footprintCollection(selected ? [selected] : []));
  }, [selectedId, scenes, ready]);

  useEffect(() => {
    if (!ready || !map.current) return;
    const source = map.current.getSource("aoi") as maplibregl.GeoJSONSource | undefined;
    source?.setData(aoiCollection(aoi));
    if (aoi) {
      const bounds = new maplibregl.LngLatBounds();
      const walk = (value: unknown) => {
        if (Array.isArray(value) && typeof value[0] === "number") {
          bounds.extend(value as [number, number]);
        } else if (Array.isArray(value)) {
          value.forEach(walk);
        }
      };
      walk(aoi.coordinates);
      if (!bounds.isEmpty()) map.current.fitBounds(bounds, { padding: 40, maxZoom: 9, duration: 600 });
    }
  }, [aoi, ready]);

  useEffect(() => {
    if (!ready || !focusBounds) return;
    const [west, south, east, north] = focusBounds;
    map.current?.fitBounds(
      [
        [west, south],
        [east, north],
      ],
      { padding: 40, maxZoom: 10, duration: 600 },
    );
  }, [focusBounds, ready]);

  useEffect(() => {
    if (!ready || !map.current) return;
    const instance = map.current;
    for (const layer of tileLayers) {
      const sourceId = `gibs-${layer.id}`;
      const active = activeLayers.includes(layer.id);
      if (active && !instance.getSource(sourceId)) {
        instance.addSource(sourceId, {
          type: "raster",
          tiles: [layer.template],
          tileSize: 256,
          attribution: "NASA GIBS",
        });
        instance.addLayer({ id: sourceId, type: "raster", source: sourceId, paint: { "raster-opacity": 0.85 } }, "selected-line");
      } else if (!active && instance.getSource(sourceId)) {
        if (instance.getLayer(sourceId)) instance.removeLayer(sourceId);
        instance.removeSource(sourceId);
      }
    }
  }, [activeLayers, tileLayers, ready]);

  useEffect(() => {
    if (!ready || !map.current) return;
    const instance = map.current;
    if (!drawing) {
      instance.dragPan.enable();
      instance.getCanvas().style.cursor = "";
      return;
    }
    instance.dragPan.disable();
    instance.getCanvas().style.cursor = "crosshair";
    drawStart.current = null;

    const toPoint = (event: maplibregl.MapMouseEvent): [number, number] => [
      Math.max(-180, Math.min(180, event.lngLat.lng)),
      Math.max(-85, Math.min(85, event.lngLat.lat)),
    ];

    const onDown = (event: maplibregl.MapMouseEvent) => {
      drawStart.current = toPoint(event);
    };
    const onUp = (event: maplibregl.MapMouseEvent) => {
      const start = drawStart.current;
      drawStart.current = null;
      if (!start) return;
      const end = toPoint(event);
      const west = Math.min(start[0], end[0]);
      const east = Math.max(start[0], end[0]);
      const south = Math.min(start[1], end[1]);
      const north = Math.max(start[1], end[1]);
      if (east - west < 1e-4 || north - south < 1e-4) return;
      onDrawAoi({
        type: "Polygon",
        coordinates: [
          [
            [west, south],
            [east, south],
            [east, north],
            [west, north],
            [west, south],
          ],
        ],
      });
      setDrawing(false);
    };

    instance.on("mousedown", onDown);
    instance.on("mouseup", onUp);
    return () => {
      instance.off("mousedown", onDown);
      instance.off("mouseup", onUp);
      instance.dragPan.enable();
      instance.getCanvas().style.cursor = "";
    };
  }, [drawing, onDrawAoi, ready]);

  return (
    <div className="relative h-full w-full">
      <div ref={container} className="h-full w-full" role="application" aria-label="Satellite imagery map" />

      <div className="pointer-events-none absolute left-3 top-3 z-10 flex flex-col gap-2">
        <div className="pointer-events-auto flex flex-wrap gap-1 rounded-[4px] border border-line bg-surface/95 p-1 shadow-none">
          <button
            type="button"
            onClick={() => setDrawing((value) => !value)}
            aria-pressed={drawing}
            className={`rounded-[3px] px-2 py-1 text-xs font-semibold ${
              drawing ? "bg-info/20 text-info" : "text-fg-2 hover:text-fg"
            }`}
          >
            {drawing ? "Drag on map…" : "Draw AOI"}
          </button>
          {tileLayers.map((layer) => {
            const active = activeLayers.includes(layer.id);
            return (
              <button
                key={layer.id}
                type="button"
                aria-pressed={active}
                onClick={() =>
                  setActiveLayers((current) =>
                    current.includes(layer.id)
                      ? current.filter((id) => id !== layer.id)
                      : [...current, layer.id],
                  )
                }
                className={`rounded-[3px] px-2 py-1 text-xs ${
                  active ? "bg-info/20 text-info" : "text-fg-2 hover:text-fg"
                }`}
              >
                {layer.name}
              </button>
            );
          })}
        </div>
      </div>

      {ready && scenes.length === 0 && !aoi ? (
        <div className="pointer-events-none absolute inset-x-0 bottom-8 z-10 flex justify-center">
          <p className="rounded-full border border-line bg-surface/95 px-3 py-1 text-xs text-fg-2 shadow-none">
            Draw an AOI or type a bbox, then run a search
          </p>
        </div>
      ) : null}
    </div>
  );
}
