import { AdminAnalyticsPanel } from "@/components/admin/AdminAnalyticsPanel";

export const metadata = {
  title: "Analytics avancés — Admin",
};

export default function AdminAnalyticsPage() {
  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Analytics avancés</h1>
      <p className="mt-2 text-steel">
        Visualisations d&apos;usage — aucune donnée personnelle identifiable (IP hashée).
      </p>
      <div className="mt-8">
        <AdminAnalyticsPanel />
      </div>
    </div>
  );
}
