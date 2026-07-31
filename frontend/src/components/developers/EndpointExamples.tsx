"use client";

import { useState } from "react";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { API_ENDPOINTS } from "@/lib/developers-docs";

type Lang = "curl" | "python" | "javascript";

export function EndpointExamples() {
  const [lang, setLang] = useState<Lang>("curl");

  return (
    <div className="space-y-6">
      <div className="flex gap-2">
        {(["curl", "python", "javascript"] as Lang[]).map((l) => (
          <button
            key={l}
            type="button"
            onClick={() => setLang(l)}
            className={`px-3 py-1 text-sm capitalize ${lang === l ? "bg-ember text-white" : "bg-ash text-steel hover:text-graphite"}`}
          >
            {l === "curl" ? "cURL" : l}
          </button>
        ))}
      </div>

      {API_ENDPOINTS.map((ep) => (
        <Card key={ep.path} className="p-6" id={ep.path.replace(/\//g, "-")}>
          <div className="flex flex-wrap items-center gap-2">
            <span className="bg-ember/10 px-2 py-0.5 font-mono text-xs text-ember">{ep.method}</span>
            <code className="text-sm text-graphite">{ep.path}</code>
          </div>
          <CardDescription className="mt-2">{ep.description}</CardDescription>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-xs text-graphite">{ep[lang]}</pre>
        </Card>
      ))}
    </div>
  );
}
