import { notFound } from "next/navigation";
import { ReuseDetailView } from "@/components/reuses/ReuseDetailView";
import { getCurrentUser } from "@/lib/api-server";
import { CommentList } from "@/lib/community";
import { Reuse } from "@/lib/reuses";

async function getReuse(slug: string): Promise<Reuse | null> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/reuses/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const reuse = await getReuse(slug);
  return { title: reuse?.title ?? "Réutilisation" };
}

async function getReuseComments(slug: string): Promise<CommentList> {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${base}/reuses/${slug}/comments`, { cache: "no-store" });
  if (!response.ok) return { items: [], total: 0, page: 1, page_size: 20 };
  return response.json();
}

export default async function ReutilisationDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const [reuse, user, comments] = await Promise.all([
    getReuse(slug),
    getCurrentUser(),
    getReuseComments(slug),
  ]);
  if (!reuse || reuse.status !== "published") notFound();

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <ReuseDetailView reuse={reuse} user={user} initialComments={comments} />
    </div>
  );
}
