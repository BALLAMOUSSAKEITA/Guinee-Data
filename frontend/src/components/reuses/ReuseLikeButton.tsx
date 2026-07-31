"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

export function ReuseLikeButton({
  slug,
  initialCount = 0,
  initialLiked = false,
  loggedIn,
}: {
  slug: string;
  initialCount?: number;
  initialLiked?: boolean;
  loggedIn: boolean;
}) {
  const [count, setCount] = useState(initialCount);
  const [liked, setLiked] = useState(initialLiked);
  const [loading, setLoading] = useState(false);

  async function toggle() {
    if (!loggedIn) {
      window.location.href = "/connexion";
      return;
    }
    setLoading(true);
    const response = await fetch(`/api/reuses/${slug}/like`, { method: "POST" });
    const data = await response.json();
    if (response.ok) {
      setLiked(data.liked);
      setCount(data.like_count);
    }
    setLoading(false);
  }

  return (
    <Button
      type="button"
      variant={liked ? "default" : "outline"}
      size="sm"
      disabled={loading}
      onClick={toggle}
    >
      {liked ? "♥" : "♡"} {count} j&apos;aime{count !== 1 ? "s" : ""}
    </Button>
  );
}
