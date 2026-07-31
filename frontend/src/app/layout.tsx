import type { Metadata } from "next";
import { Inter, Space_Grotesk } from "next/font/google";
import { Footer } from "@/components/layout/Footer";
import { Header } from "@/components/layout/Header";
import { MaintenanceGate } from "@/components/layout/MaintenanceGate";
import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

const spaceGrotesk = Space_Grotesk({
  variable: "--font-space-grotesk",
  subsets: ["latin"],
  weight: "400",
});

export const metadata: Metadata = {
  title: {
    default: "Data Guinée — Plateforme des Données Publiques",
    template: "%s | Data Guinée",
  },
  description:
    "La plateforme nationale des données publiques de la République de Guinée. Transparence, innovation et développement.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr" className={`${inter.variable} ${spaceGrotesk.variable} h-full`}>
      <body className="flex min-h-full flex-col antialiased">
        <Header />
        <main className="flex-1">
          <MaintenanceGate>{children}</MaintenanceGate>
        </main>
        <Footer />
      </body>
    </html>
  );
}
