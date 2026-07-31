"use client";

import { Resource } from "@/lib/datasets";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface ResourceVersionTimelineProps {
  slug: string;
  resources: Resource[];
}

export function ResourceVersionTimeline({ slug, resources }: ResourceVersionTimelineProps) {
  const versioned = resources.filter((r) => r.versions && r.versions.length > 0);
  if (versioned.length === 0) return null;

  return (
    <section className="mt-10 border-t border-mist pt-10">
      <h2 className="font-display text-2xl text-graphite">Historique des versions</h2>
      <p className="mt-2 text-sm text-steel">
        Consultez et téléchargez les versions antérieures de chaque ressource.
      </p>
      <div className="mt-6 space-y-8">
        {versioned.map((resource) => (
          <div key={resource.id}>
            <h3 className="font-medium text-graphite">{resource.title}</h3>
            <ol className="relative mt-4 border-l border-mist pl-6">
              {(resource.versions ?? []).map((v) => (
                <li key={v.id} className="mb-6 ml-2">
                  <span className="absolute -left-1.5 mt-1.5 h-3 w-3 rounded-full bg-ember" />
                  <div className="flex flex-wrap items-baseline gap-2">
                    <span className="font-medium text-graphite">Version {v.version_number}</span>
                    <span className="text-xs text-steel">
                      {new Date(v.created_at).toLocaleString("fr-FR")}
                    </span>
                    {v.created_by_name && (
                      <span className="text-xs text-steel">— {v.created_by_name}</span>
                    )}
                  </div>
                  {v.changelog && (
                    <p className="mt-1 text-sm text-steel">{v.changelog}</p>
                  )}
                  <a
                    href={`${API_URL}/datasets/${slug}/resources/${resource.id}/download?version_id=${v.id}`}
                    className="mt-2 inline-block text-sm text-ember hover:underline"
                  >
                    Télécharger cette version
                  </a>
                </li>
              ))}
            </ol>
          </div>
        ))}
      </div>
    </section>
  );
}
