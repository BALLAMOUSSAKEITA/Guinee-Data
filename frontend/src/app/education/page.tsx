import { THEMATIC_PORTALS, ThematicPortalPage } from "@/components/portals/ThematicPortalPage";

export const metadata = { title: "Open Data Éducation — Guinée" };

export default async function EducationPortalPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string }>;
}) {
  const sp = await searchParams;
  const page = Math.max(1, Number(sp.page) || 1);
  return <ThematicPortalPage config={THEMATIC_PORTALS.education} page={page} />;
}
