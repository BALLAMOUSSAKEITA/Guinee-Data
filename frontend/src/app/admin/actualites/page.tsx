import { AdminNewsPanel } from "@/components/admin/AdminNewsPanel";

export const metadata = { title: "Actualités — Admin" };

export default function AdminNewsPage() {
  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Gestion des actualités</h1>
      <p className="mt-2 text-steel">Blog, success stories et événements open data.</p>
      <div className="mt-8">
        <AdminNewsPanel />
      </div>
    </div>
  );
}
