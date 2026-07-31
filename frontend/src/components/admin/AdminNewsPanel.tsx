"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { NewsArticle, ARTICLE_TYPE_LABELS } from "@/lib/news";

export function AdminNewsPanel() {
  const router = useRouter();
  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    title: "",
    excerpt: "",
    content: "",
    article_type: "news",
    status: "draft",
  });
  const [error, setError] = useState("");

  function load() {
    fetch("/api/admin/news")
      .then((r) => r.json())
      .then((d) => setArticles(d.items ?? []))
      .finally(() => setLoading(false));
  }

  useEffect(() => { load(); }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const response = await fetch("/api/admin/news", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });
    const data = await response.json();
    if (!response.ok) {
      setError(data.detail ?? "Erreur");
      return;
    }
    setShowForm(false);
    setForm({ title: "", excerpt: "", content: "", article_type: "news", status: "draft" });
    load();
    router.refresh();
  }

  async function togglePublish(slug: string, currentStatus: string) {
    const status = currentStatus === "published" ? "draft" : "published";
    await fetch(`/api/admin/news/${slug}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
    load();
  }

  if (loading) return <p className="text-steel">Chargement…</p>;

  return (
    <div>
      <div className="flex items-center justify-between gap-4">
        <p className="text-steel">{articles.length} article(s)</p>
        <Button onClick={() => setShowForm(!showForm)}>
          {showForm ? "Annuler" : "Nouvel article"}
        </Button>
      </div>

      {showForm && (
        <Card className="mt-6">
          <CardTitle>Créer un article</CardTitle>
          <form onSubmit={handleCreate} className="mt-4 space-y-4">
            <Input label="Titre" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
            <Input label="Extrait" value={form.excerpt} onChange={(e) => setForm({ ...form, excerpt: e.target.value })} required />
            <div>
              <label className="mb-1.5 block text-sm text-steel">Contenu</label>
              <textarea
                value={form.content}
                onChange={(e) => setForm({ ...form, content: e.target.value })}
                rows={8}
                className="w-full border border-mist bg-canvas px-4 py-2.5"
                required
              />
            </div>
            <select
              value={form.article_type}
              onChange={(e) => setForm({ ...form, article_type: e.target.value })}
              className="border border-mist bg-canvas px-4 py-2.5"
            >
              {Object.entries(ARTICLE_TYPE_LABELS).map(([v, l]) => (
                <option key={v} value={v}>{l}</option>
              ))}
            </select>
            {error && <p className="text-sm text-ember">{error}</p>}
            <Button type="submit">Enregistrer</Button>
          </form>
        </Card>
      )}

      <div className="mt-8 space-y-4">
        {articles.map((a) => (
          <Card key={a.id}>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="font-medium text-graphite">{a.title}</p>
                <p className="mt-1 text-sm text-steel">{a.excerpt.slice(0, 120)}…</p>
                <p className="mt-2 text-xs text-slate">
                  {ARTICLE_TYPE_LABELS[a.article_type]} · {a.status}
                </p>
              </div>
              <div className="flex gap-2">
                <Button size="sm" variant="outline" onClick={() => togglePublish(a.slug, a.status ?? "draft")}>
                  {a.status === "published" ? "Dépublier" : "Publier"}
                </Button>
                {a.status === "published" && (
                  <a href={`/actualites/${a.slug}`} className="text-sm text-ember hover:underline self-center">
                    Voir →
                  </a>
                )}
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
