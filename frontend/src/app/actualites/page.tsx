import Link from "next/link";
import { NewsList, ARTICLE_TYPE_LABELS } from "@/lib/news";
import { Badge } from "@/components/ui/Badge";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function fetchNews(page: number): Promise<NewsList> {
  const response = await fetch(`${API_URL}/news?page=${page}&page_size=10`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 10 };
  return response.json();
}

export default async function ActualitesPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string }>;
}) {
  const sp = await searchParams;
  const page = Math.max(1, Number(sp.page) || 1);
  const data = await fetchNews(page);
  const totalPages = Math.ceil(data.total / data.page_size);

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <Badge variant="ember">Communauté</Badge>
      <h1 className="mt-3 font-display text-4xl text-graphite">Actualités</h1>
      <p className="mt-2 text-steel">
        Nouvelles, success stories et événements open data en Guinée.
      </p>

      {data.items.length === 0 ? (
        <p className="mt-10 text-steel">Aucun article publié pour le moment.</p>
      ) : (
        <div className="mt-10 space-y-8">
          {data.items.map((article) => (
            <Link key={article.id} href={`/actualites/${article.slug}`}>
              <Card className="transition-colors hover:border-ember">
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant="outline">
                    {ARTICLE_TYPE_LABELS[article.article_type] ?? article.article_type}
                  </Badge>
                  {article.published_at && (
                    <span className="text-xs text-steel">
                      {new Date(article.published_at).toLocaleDateString("fr-FR")}
                    </span>
                  )}
                </div>
                <CardTitle className="mt-3">{article.title}</CardTitle>
                <CardDescription className="mt-2">{article.excerpt}</CardDescription>
              </Card>
            </Link>
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <nav className="mt-10 flex justify-center gap-2" aria-label="Pagination">
          {Array.from({ length: Math.min(totalPages, 10) }, (_, i) => i + 1).map((p) => (
            <Link
              key={p}
              href={`/actualites?page=${p}`}
              className={`px-3 py-1 text-sm ${p === page ? "bg-ember text-canvas" : "border border-mist text-graphite"}`}
              aria-current={p === page ? "page" : undefined}
            >
              {p}
            </Link>
          ))}
        </nav>
      )}
    </div>
  );
}

export const metadata = { title: "Actualités" };
