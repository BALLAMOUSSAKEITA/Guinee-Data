import { THEMATIC_PORTALS, ThematicPortalPage } from "@/components/portals/ThematicPortalPage";

export const metadata = { title: "Open Data Économie — Guinée" };

export default async function EconomiePortalPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string }>;
}) {
  const sp = await searchParams;
  const page = Math.max(1, Number(sp.page) || 1);
  return <ThematicPortalPage config={THEMATIC_PORTALS.economie} page={page} />;
}
