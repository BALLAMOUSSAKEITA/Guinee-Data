"use client";

import { useState } from "react";
import { Comment, CommentList, authorDisplayName } from "@/lib/community";
import { Button } from "@/components/ui/Button";
import { AuthUser } from "@/lib/auth";

interface CommentsSectionProps {
  targetType: "dataset" | "reuse";
  slug: string;
  user: AuthUser | null;
  initialData?: CommentList;
  sortable?: boolean;
  showSolution?: boolean;
}

export function CommentsSection({
  targetType,
  slug,
  user,
  initialData,
  sortable = false,
  showSolution = false,
}: CommentsSectionProps) {
  const [data, setData] = useState<CommentList>(
    initialData ?? { items: [], total: 0, page: 1, page_size: 20 },
  );
  const [content, setContent] = useState("");
  const [replyTo, setReplyTo] = useState<string | null>(null);
  const [sort, setSort] = useState<"date" | "popular">("date");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const basePath = targetType === "dataset" ? "datasets" : "reuses";

  async function loadComments(nextSort = sort) {
    const params = new URLSearchParams({ page: "1", page_size: "20" });
    if (sortable && nextSort) params.set("sort", nextSort);
    const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const response = await fetch(`${base}/${basePath}/${slug}/comments?${params.toString()}`);
    if (response.ok) setData(await response.json());
  }

  async function changeSort(nextSort: "date" | "popular") {
    setSort(nextSort);
    await loadComments(nextSort);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!user) return;
    setError("");
    setLoading(true);
    try {
      const response = await fetch(`/api/${basePath}/${slug}/comments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content, parent_id: replyTo }),
      });
      const result = await response.json();
      if (!response.ok) {
        setError(typeof result.detail === "string" ? result.detail : "Erreur");
        return;
      }
      setContent("");
      setReplyTo(null);
      await loadComments();
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(commentId: string) {
    const response = await fetch(`/api/comments/${commentId}`, { method: "DELETE" });
    if (response.ok) await loadComments();
  }

  async function handleMarkSolution(commentId: string) {
    const response = await fetch(`/api/comments/${commentId}/solution`, { method: "POST" });
    if (response.ok) await loadComments();
  }

  function renderComment(c: Comment, isReply = false) {
    const isOwner = user?.id === c.author.id;
    return (
      <div key={c.id} className={`border border-mist p-4 ${isReply ? "ml-8 mt-2" : "mt-4"}`}>
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className="text-sm font-medium text-graphite">{authorDisplayName(c.author)}</p>
            <p className="mt-1 text-sm text-steel whitespace-pre-wrap">{c.content}</p>
            {c.is_solution && (
              <span className="mt-2 inline-block bg-ember/10 px-2 py-0.5 text-xs text-ember">
                ✓ Solution
              </span>
            )}
          </div>
          <span className="text-xs text-slate shrink-0">
            {new Date(c.created_at).toLocaleDateString("fr-FR")}
          </span>
        </div>
        <div className="mt-2 flex flex-wrap gap-3 text-xs">
          {user && !isReply && (
            <button type="button" onClick={() => setReplyTo(c.id)} className="text-ember hover:underline">
              Répondre
            </button>
          )}
          {isOwner && (
            <button type="button" onClick={() => handleDelete(c.id)} className="text-steel hover:text-red-600">
              Supprimer
            </button>
          )}
          {showSolution && user && !isReply && (
            <button type="button" onClick={() => handleMarkSolution(c.id)} className="text-steel hover:text-ember">
              Marquer solution
            </button>
          )}
        </div>
        {c.replies.map((r) => renderComment(r, true))}
      </div>
    );
  }

  return (
    <div>
      {sortable && (
        <div className="mb-4 flex gap-2 text-sm">
          <button
            type="button"
            onClick={() => changeSort("date")}
            className={sort === "date" ? "text-ember" : "text-steel"}
          >
            Plus récents
          </button>
          <span className="text-mist">|</span>
          <button
            type="button"
            onClick={() => changeSort("popular")}
            className={sort === "popular" ? "text-ember" : "text-steel"}
          >
            Populaires
          </button>
        </div>
      )}

      {data.items.length === 0 ? (
        <p className="text-sm text-steel">Aucun commentaire pour le moment.</p>
      ) : (
        data.items.map((c) => renderComment(c))
      )}

      {user ? (
        <form onSubmit={handleSubmit} className="mt-6 space-y-3">
          {replyTo && (
            <p className="text-xs text-steel">
              Réponse en cours…{" "}
              <button type="button" onClick={() => setReplyTo(null)} className="text-ember">Annuler</button>
            </p>
          )}
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={3}
            placeholder="Votre commentaire…"
            required
            minLength={2}
            className="w-full border border-mist bg-canvas px-4 py-2.5 text-sm"
          />
          {error && <p className="text-sm text-red-600">{error}</p>}
          <Button type="submit" disabled={loading}>
            {loading ? "Envoi…" : "Publier"}
          </Button>
        </form>
      ) : (
        <p className="mt-6 text-sm text-steel">
          <a href="/connexion" className="text-ember hover:underline">Connectez-vous</a> pour commenter.
        </p>
      )}
    </div>
  );
}
