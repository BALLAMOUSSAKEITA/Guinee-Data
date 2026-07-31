export interface NewsArticle {
  id: string;
  title: string;
  slug: string;
  excerpt: string;
  content?: string;
  article_type: string;
  status?: string;
  published_at: string | null;
  created_at: string;
  author_name?: string | null;
}

export interface NewsList {
  items: NewsArticle[];
  total: number;
  page: number;
  page_size: number;
}

export const ARTICLE_TYPE_LABELS: Record<string, string> = {
  news: "Actualité",
  success_story: "Success story",
  event: "Événement",
};
