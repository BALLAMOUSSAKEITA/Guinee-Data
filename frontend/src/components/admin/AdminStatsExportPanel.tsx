"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

export function AdminStatsExportPanel() {
  const [period, setPeriod] = useState<"month" | "quarter" | "year">("month");
  const [loading, setLoading] = useState(false);

  async function handleExport() {
    setLoading(true);
    try {
      const response = await fetch(`/api/admin/stats/export?format=csv&period=${period}`);
      if (!response.ok) return;
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `stats-data-guinee-${period}.csv`;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mt-10 border-t border-mist pt-10">
      <h2 className="font-display text-xl text-graphite">Export statistiques</h2>
      <p className="mt-1 text-sm text-steel">Télécharger un rapport CSV pour les rapports officiels</p>
      <div className="mt-4 flex flex-wrap items-end gap-4">
        <div>
          <label className="mb-1.5 block text-sm text-steel">Période</label>
          <select
            value={period}
            onChange={(e) => setPeriod(e.target.value as "month" | "quarter" | "year")}
            className="border border-mist bg-canvas px-4 py-2.5 text-sm"
          >
            <option value="month">Mois</option>
            <option value="quarter">Trimestre</option>
            <option value="year">Année</option>
          </select>
        </div>
        <Button onClick={handleExport} disabled={loading}>
          {loading ? "Export…" : "Exporter CSV"}
        </Button>
      </div>
    </div>
  );
}
