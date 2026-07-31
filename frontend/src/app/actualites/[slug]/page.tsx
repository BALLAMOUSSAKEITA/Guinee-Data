import Link from "next/link";
import { notFound } from "next/navigation";
import { NewsArticle, ARTICLE_TYPE_LABELS } from "@/lib/news";
import { Badge } from "@/components/ui/Badge";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function fetchArticle(slug: string): Promise<NewsArticle | null> {
  const response = await fetch(`${API_URL}/news/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

export default async function ActualiteDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const article = await fetchArticle(slug);
  if (!article) notFound();

  return (
    <article className="mx-auto max-w-3xl px-4 py-12 sm:px-6 lg:px-8">
      <nav className="mb-6 text-sm text-steel" aria-label="Fil d'Ariane">
        <Link href="/" className="hover:text-ember">Accueil</Link>
        {" / "}
        <Link href="/actualites" className="hover:text-ember">Actualités</Link>
        {" / "}
        <span className="text-graphite">{article.title}</span>
      </nav>

      <Badge variant="outline">
        {ARTICLE_TYPE_LABELS[article.article_type] ?? article.article_type}
      </Badge>
      <h1 className="mt-4 font-display text-4xl text-graphite">{article.title}</h1>
      <p className="mt-4 text-sm text-steel">
        {article.published_at && new Date(article.published_at).toLocaleDateString("fr-FR")}
        {article.author_name && ` · ${article.author_name}`}
      </p>

      <div className="prose mt-10 max-w-none whitespace-pre-wrap text-steel leading-relaxed">
        {article.content}
      </div>
    </article>
  );
}
