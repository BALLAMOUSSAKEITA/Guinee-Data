"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useState } from "react";
import { ORG_TYPES } from "@/lib/organizations";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

interface OrganizationFiltersProps {
  initialQ?: string;
  initialType?: string;
  initialPage: number;
  total: number;
  pageSize: number;
}

export function OrganizationFilters({
  initialQ = "",
  initialType = "",
  initialPage,
  total,
  pageSize,
}: OrganizationFiltersProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [q, setQ] = useState(initialQ);
  const [orgType, setOrgType] = useState(initialType);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const applyFilters = useCallback(
    (page: number) => {
      const params = new URLSearchParams(searchParams.toString());
      if (q.trim()) params.set("q", q.trim());
      else params.delete("q");
      if (orgType) params.set("org_type", orgType);
      else params.delete("org_type");
      if (page > 1) params.set("page", String(page));
      else params.delete("page");
      router.push(`/organisations?${params.toString()}`);
    },
    [q, orgType, router, searchParams],
  );

  return (
    <div className="mb-8 space-y-4 border border-mist bg-ash p-4">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Input
          label="Rechercher"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Nom ou description…"
          onKeyDown={(e) => e.key === "Enter" && applyFilters(1)}
        />
        <div>
          <label className="mb-1.5 block text-sm text-steel">Type</label>
          <select
            value={orgType}
            onChange={(e) => setOrgType(e.target.value)}
            className="w-full border border-mist bg-canvas px-4 py-2.5 text-graphite focus:border-ember focus:outline-none"
          >
            <option value="">Tous les types</option>
            {ORG_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <Button type="button" onClick={() => applyFilters(1)} className="w-full sm:w-auto">
            Filtrer
          </Button>
        </div>
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-between border-t border-mist pt-4">
          <p className="text-sm text-steel">
            Page {initialPage} sur {totalPages}
          </p>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={initialPage <= 1}
              onClick={() => applyFilters(initialPage - 1)}
            >
              Précédent
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={initialPage >= totalPages}
              onClick={() => applyFilters(initialPage + 1)}
            >
              Suivant
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
