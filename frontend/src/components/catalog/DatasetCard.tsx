import Link from "next/link";
import { Dataset } from "@/lib/datasets";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

interface DatasetCardProps {
  dataset: Dataset;
}

export function DatasetCard({ dataset }: DatasetCardProps) {
  return (
    <Link href={`/donnees/${dataset.slug}`}>
      <Card className="h-full transition-colors hover:border-ember">
        <CardTitle className="line-clamp-2">{dataset.title}</CardTitle>
        <CardDescription className="mt-2 line-clamp-2">
          {dataset.description}
        </CardDescription>
        <div className="mt-4 flex flex-wrap gap-2">
          {dataset.theme_names.slice(0, 2).map((t) => (
            <Badge key={t} variant="ember">{t}</Badge>
          ))}
          {(dataset.resource_formats ?? []).slice(0, 3).map((f) => (
            <Badge key={f} variant="outline">{f.toUpperCase()}</Badge>
          ))}
        </div>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-xs text-slate">
          <span>{dataset.organization_name}</span>
          <span>{new Date(dataset.updated_at).toLocaleDateString("fr-FR")}</span>
        </div>
        {dataset.license_name && (
          <p className="mt-2 text-xs text-steel">{dataset.license_name}</p>
        )}
      </Card>
    </Link>
  );
}
