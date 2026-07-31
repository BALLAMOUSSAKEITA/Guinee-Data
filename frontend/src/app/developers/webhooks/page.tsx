import Link from "next/link";
import { Card, CardTitle } from "@/components/ui/Card";

export const metadata = { title: "Webhooks — Développeurs" };

export default function DevelopersWebhooksPage() {
  return (
    <div className="px-4 py-12 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <nav className="mb-6 text-sm text-steel">
          <Link href="/developers" className="hover:text-ember">Développeurs</Link>
          {" / Webhooks"}
        </nav>

        <h1 className="font-display text-4xl text-graphite">Sécurité des webhooks</h1>
        <p className="mt-4 text-steel">
          Chaque requête webhook inclut un en-tête{" "}
          <code className="text-sm">X-DataGuinee-Signature: sha256=…</code> calculé avec votre secret.
        </p>

        <Card className="mt-8 p-6">
          <CardTitle>Vérification Python</CardTitle>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`import hashlib
import hmac

def verify_webhook(payload: bytes, secret: str, signature: str) -> bool:
    expected = "sha256=" + hmac.new(
        secret.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)

# Dans votre handler Flask/FastAPI :
# raw_body = request.body
# sig = request.headers.get("X-DataGuinee-Signature")
# assert verify_webhook(raw_body, WEBHOOK_SECRET, sig)`}
          </pre>
        </Card>

        <Card className="mt-6 p-6">
          <CardTitle>Format du payload</CardTitle>
          <pre className="mt-4 overflow-x-auto bg-ash p-4 text-sm text-graphite">
{`{
  "event": "dataset.published",
  "timestamp": "2026-07-31T12:00:00+00:00",
  "data": {
    "id": "uuid",
    "slug": "mon-jeu",
    "title": "Mon jeu",
    "status": "published",
    "organization_id": "uuid",
    "updated_at": "..."
  }
}`}
          </pre>
        </Card>

        <p className="mt-6 text-sm text-steel">
          Configurez vos webhooks depuis{" "}
          <Link href="/mon-compte/webhooks" className="text-ember hover:underline">
            Mon compte → Webhooks
          </Link>
          . Timeout de livraison : 10 s · 3 tentatives avec backoff exponentiel.
        </p>
      </div>
    </div>
  );
}
