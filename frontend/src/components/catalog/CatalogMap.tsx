"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface GeoMarker {
  slug: string;
  title: string;
  bbox: [number, number, number, number];
}

export function CatalogMap() {
  const mapRef = useRef<HTMLDivElement>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const [markers, setMarkers] = useState<GeoMarker[]>([]);

  useEffect(() => {
    fetch(`${API_URL}/catalog/geo-datasets`)
      .then((r) => r.json())
      .then((data) => setMarkers(data.items ?? []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!mapRef.current) return;

    let map: import("leaflet").Map | null = null;

    (async () => {
      const L = (await import("leaflet")).default;
      await import("leaflet/dist/leaflet.css");

      if (!mapRef.current || mapRef.current.dataset.initialized) return;
      mapRef.current.dataset.initialized = "1";

      map = L.map(mapRef.current).setView([10.5, -10.5], 7);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "© OpenStreetMap",
      }).addTo(map);

      try {
        const regionsRes = await fetch(`${API_URL}/geo/regions`);
        if (regionsRes.ok) {
          const geojson = await regionsRes.json();
          L.geoJSON(geojson, {
            style: { color: "#c45c26", weight: 1, fillOpacity: 0.05 },
          }).addTo(map);
        }
      } catch {
        /* optional overlay */
      }

      markers.forEach((m) => {
        const [minLon, minLat, maxLon, maxLat] = m.bbox;
        const bounds = L.latLngBounds([minLat, minLon], [maxLat, maxLon]);
        const rect = L.rectangle(bounds, {
          color: "#1a5f4a",
          weight: 2,
          fillOpacity: 0.15,
        });
        rect.bindPopup(`<strong>${m.title}</strong><br/><a href="/donnees/${m.slug}">Voir le jeu</a>`);
        rect.on("click", () => {
          const bbox = `${minLon},${minLat},${maxLon},${maxLat}`;
          const params = new URLSearchParams(searchParams.toString());
          params.set("bbox", bbox);
          params.delete("page");
          router.push(`/donnees?${params.toString()}`);
        });
        rect.addTo(map!);
      });

      map.on("moveend", () => {
        const bounds = map!.getBounds();
        const bbox = `${bounds.getWest()},${bounds.getSouth()},${bounds.getEast()},${bounds.getNorth()}`;
        const params = new URLSearchParams(searchParams.toString());
        if (params.get("bbox") !== bbox) {
          params.set("bbox", bbox);
          params.delete("page");
        }
      });
    })();

    return () => {
      map?.remove();
      if (mapRef.current) delete mapRef.current.dataset.initialized;
    };
  }, [markers, router, searchParams]);

  return (
    <div className="mb-8">
      <h2 className="mb-2 font-medium text-graphite">Carte des jeux géolocalisés</h2>
      <p className="mb-3 text-sm text-steel">
        Cliquez sur une zone ou déplacez la carte pour filtrer par emprise géographique.
      </p>
      <div ref={mapRef} className="h-72 w-full border border-mist" />
    </div>
  );
}
