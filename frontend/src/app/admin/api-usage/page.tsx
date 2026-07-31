import { AdminApiUsagePanel } from "@/components/admin/AdminApiUsagePanel";

export const metadata = {
  title: "Usage API — Admin",
};

export default function AdminApiUsagePage() {
  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Usage API</h1>
      <div className="mt-8">
        <AdminApiUsagePanel />
      </div>
    </div>
  );
}
