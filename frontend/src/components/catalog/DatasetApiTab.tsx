"use client";

import { Dataset } from "@/lib/datasets";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface DatasetApiTabProps {
  dataset: Dataset;
}

export function DatasetApiTab({ dataset }: DatasetApiTabProps) {
  const hasTabular = dataset.resources.some(
    (r) => ["csv", "json"].includes(r.format?.toLowerCase()) || r.resource_type === "api",
  );
  const dataUrl = `${API_BASE}/api/v1/datasets/${dataset.slug}/data`;
  const detailUrl = `${API_BASE}/api/v1/datasets/${dataset.slug}`;

  return (
    <div className="space-y-6">
      <p className="text-sm text-steel">
        Accédez aux données de ce jeu via l&apos;API REST publique, sans téléchargement de fichier.
      </p>

      <div>
        <h3 className="text-sm font-medium text-graphite">Endpoints</h3>
        <ul className="mt-2 space-y-2 font-mono text-xs text-steel">
          <li>
            <span className="text-ember">GET</span> {detailUrl}
          </li>
          {hasTabular && (
            <li>
              <span className="text-ember">GET</span> {dataUrl}
              <span className="ml-2 text-slate">?page=1&amp;page_size=50&amp;colonne=valeur</span>
            </li>
          )}
        </ul>
      </div>

      {hasTabular ? (
        <pre className="overflow-x-auto bg-ash p-4 text-xs text-graphite">
{`curl "${dataUrl}?page=1&page_size=10"

# Python
import requests
r = requests.get("${dataUrl}", params={"page": 1, "page_size": 50})
print(r.json()["items"])`}
        </pre>
      ) : (
        <p className="text-sm text-steel">
          Ce jeu n&apos;a pas encore de ressource CSV/JSON queryable. Consultez les métadonnées via l&apos;endpoint détail.
        </p>
      )}

      <p className="text-sm text-steel">
        Jeux catalogue API intégrés :{" "}
        <code>catalogue-organisations</code>, <code>catalogue-thematiques</code>,{" "}
        <code>catalogue-datasets</code>
      </p>
    </div>
  );
}
