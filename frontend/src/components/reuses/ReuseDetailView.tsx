"use client";

import Link from "next/link";
import { Reuse, authorName, reuseTypeLabel } from "@/lib/reuses";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { CommentsSection } from "@/components/community/CommentsSection";
import { ReuseLikeButton } from "@/components/reuses/ReuseLikeButton";
import { ReportModal } from "@/components/community/ReportModal";
import { AuthUser } from "@/lib/auth";
import { CommentList } from "@/lib/community";

export function ReuseDetailView({
  reuse,
  user = null,
  initialComments,
}: {
  reuse: Reuse;
  user?: AuthUser | null;
  initialComments?: CommentList;
}) {
  return (
    <div>
      <nav className="mb-6 text-sm text-steel">
        <Link href="/" className="hover:text-ember">Accueil</Link>
        {" / "}
        <Link href="/reutilisations" className="hover:text-ember">Réutilisations</Link>
        {" / "}
        <span className="text-graphite">{reuse.title}</span>
      </nav>

      {reuse.image_url && (
        // eslint-disable-next-line @next/next/no-img-element
        <img
          src={reuse.image_url}
          alt={reuse.title}
          className="mb-8 max-h-80 w-full object-cover"
        />
      )}

      <h1 className="font-display text-4xl text-graphite">{reuse.title}</h1>
      <div className="mt-4 flex flex-wrap items-center gap-4">
        <Badge variant="ember">{reuseTypeLabel(reuse.reuse_type)}</Badge>
        <ReuseLikeButton
          slug={reuse.slug}
          initialCount={reuse.like_count ?? 0}
          initialLiked={reuse.liked_by_user ?? false}
          loggedIn={Boolean(user)}
        />
        <ReportModal targetType="reuse" targetId={reuse.id} />
      </div>

      <p className="mt-4 text-steel">
        Par {authorName(reuse)} · {new Date(reuse.created_at).toLocaleDateString("fr-FR")}
      </p>

      <Card className="mt-8">
        <CardTitle>Description</CardTitle>
        <CardDescription className="mt-3 text-base leading-relaxed text-steel">
          {reuse.description}
        </CardDescription>
      </Card>

      <div className="mt-8">
        <a href={reuse.url} target="_blank" rel="noopener noreferrer">
          <Button size="lg">Accéder à l&apos;application →</Button>
        </a>
      </div>

      {reuse.datasets.length > 0 && (
        <Card className="mt-10">
          <CardTitle>Jeux de données utilisés</CardTitle>
          <ul className="mt-4 space-y-2">
            {reuse.datasets.map((d) => (
              <li key={d.id}>
                <Link href={`/donnees/${d.slug}`} className="text-ember hover:underline">
                  {d.title}
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      )}

      <div className="mt-10 border-t border-mist pt-10">
        <CardTitle className="mb-4">Commentaires</CardTitle>
        <CommentsSection
          targetType="reuse"
          slug={reuse.slug}
          user={user}
          initialData={initialComments}
        />
      </div>
    </div>
  );
}
