import Link from "next/link";
import { Reuse, authorName, reuseTypeLabel } from "@/lib/reuses";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

export function ReuseCard({ reuse }: { reuse: Reuse }) {
  return (
    <Link href={`/reutilisations/${reuse.slug}`}>
      <Card className="h-full overflow-hidden transition-colors hover:border-ember">
        {reuse.image_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={reuse.image_url}
            alt={reuse.title}
            className="mb-4 h-40 w-full object-cover"
          />
        ) : (
          <div className="mb-4 flex h-40 items-center justify-center bg-ash font-display text-3xl text-steel">
            {reuseTypeLabel(reuse.reuse_type).charAt(0)}
          </div>
        )}
        <CardTitle className="line-clamp-2">{reuse.title}</CardTitle>
        <CardDescription className="mt-2 line-clamp-2">{reuse.description}</CardDescription>
        <div className="mt-4 flex flex-wrap gap-2">
          <Badge variant="ember">{reuseTypeLabel(reuse.reuse_type)}</Badge>
          {(reuse.like_count ?? 0) > 0 && (
            <Badge variant="outline">♥ {reuse.like_count}</Badge>
          )}
          {reuse.datasets.slice(0, 2).map((d) => (
            <Badge key={d.id} variant="outline">{d.title.slice(0, 20)}</Badge>
          ))}
        </div>
        <p className="mt-4 text-xs text-steel">Par {authorName(reuse)}</p>
      </Card>
    </Link>
  );
}
