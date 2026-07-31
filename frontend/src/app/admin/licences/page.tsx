import { fetchBackend } from "@/lib/api-server";
import { License } from "@/lib/datasets";
import { Card, CardTitle } from "@/components/ui/Card";

export const metadata = { title: "Administration — Licences" };

export default async function AdminLicencesPage() {
  const licenses = await fetchBackend<License[]>("/admin/licenses");
  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Licences</h1>
      <div className="mt-8 space-y-2">
        {licenses.map((l) => (
          <Card key={l.id}>
            <CardTitle>{l.name}</CardTitle>
            <p className="mt-1 text-sm text-steel">{l.slug}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}
