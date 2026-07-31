const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface EndpointDoc {
  method: string;
  path: string;
  description: string;
  curl: string;
  python: string;
  javascript: string;
}

export const API_ENDPOINTS: EndpointDoc[] = [
  {
    method: "GET",
    path: "/api/v1/datasets",
    description: "Liste paginée des jeux publiés (filtres : q, theme, organization, format).",
    curl: `curl "${API_BASE}/api/v1/datasets?page=1&page_size=20"`,
    python: `import requests\n\nr = requests.get("${API_BASE}/api/v1/datasets", params={"page": 1, "page_size": 20})\nprint(r.json())`,
    javascript: `const res = await fetch("${API_BASE}/api/v1/datasets?page=1&page_size=20");\nconst data = await res.json();\nconsole.log(data);`,
  },
  {
    method: "GET",
    path: "/api/v1/datasets/{slug}",
    description: "Détail métadonnées d'un jeu. Ajoutez ?format=dcat pour JSON-LD.",
    curl: `curl "${API_BASE}/api/v1/datasets/mon-jeu"`,
    python: `r = requests.get("${API_BASE}/api/v1/datasets/mon-jeu")\nprint(r.json())`,
    javascript: `const res = await fetch("${API_BASE}/api/v1/datasets/mon-jeu");\nconsole.log(await res.json());`,
  },
  {
    method: "GET",
    path: "/api/v1/datasets/{slug}/resources/{id}/download",
    description: "Télécharge une ressource (redirection 302 vers le fichier).",
    curl: `curl -L "${API_BASE}/api/v1/datasets/mon-jeu/resources/UUID/download" -o data.csv`,
    python: `r = requests.get(f"${API_BASE}/api/v1/datasets/{slug}/resources/{id}/download", allow_redirects=True)\nopen("data.csv", "wb").write(r.content)`,
    javascript: `window.location.href = "${API_BASE}/api/v1/datasets/mon-jeu/resources/UUID/download";`,
  },
  {
    method: "GET",
    path: "/api/v1/organizations",
    description: "Liste des organisations productrices.",
    curl: `curl "${API_BASE}/api/v1/organizations"`,
    python: `print(requests.get("${API_BASE}/api/v1/organizations").json())`,
    javascript: `console.log(await (await fetch("${API_BASE}/api/v1/organizations")).json());`,
  },
  {
    method: "GET",
    path: "/api/v1/export/datasets.json",
    description: "Export complet des métadonnées (JSON). Filtres : theme, organization.",
    curl: `curl "${API_BASE}/api/v1/export/datasets.json" -o catalog.json`,
    python: `data = requests.get("${API_BASE}/api/v1/export/datasets.json").json()`,
    javascript: `const data = await (await fetch("${API_BASE}/api/v1/export/datasets.json")).json();`,
  },
  {
    method: "GET",
    path: "/api/v1/export/datasets.csv",
    description: "Export CSV importable dans Excel/LibreOffice.",
    curl: `curl "${API_BASE}/api/v1/export/datasets.csv" -o catalog.csv`,
    python: `open("catalog.csv","wb").write(requests.get("${API_BASE}/api/v1/export/datasets.csv").content)`,
    javascript: `/* Télécharger via navigateur ou fetch + blob */`,
  },
];

export { API_BASE };
