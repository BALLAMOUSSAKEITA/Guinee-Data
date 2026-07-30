import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardDescription, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";

const colors = [
  { name: "Graphite", token: "graphite", hex: "#202020", usage: "Textes principaux, titres" },
  { name: "Canvas White", token: "canvas", hex: "#FFFFFF", usage: "Fonds de page" },
  { name: "Ash", token: "ash", hex: "#EFEFEF", usage: "Sections alternées" },
  { name: "Steel", token: "steel", hex: "#4D4D4D", usage: "Texte secondaire" },
  { name: "Slate", token: "slate", hex: "#828282", usage: "Métadonnées" },
  { name: "Mist", token: "mist", hex: "#E8E8E8", usage: "Bordures" },
  { name: "Ember Orange", token: "ember", hex: "#FF682C", usage: "Accents, liens" },
  { name: "Brass", token: "brass", hex: "#816729", usage: "Accent secondaire" },
];

export const metadata = {
  title: "Design System",
};

export default function DesignSystemPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="mb-12">
        <Badge variant="ember">Ventriloc</Badge>
        <h1 className="mt-4 font-display text-4xl text-graphite">Design System</h1>
        <p className="mt-3 max-w-2xl text-steel">
          Style éditorial monochrome avec une touche Ember Orange. Polices : Space Grotesk
          (titres, poids 400) et Inter (corps).
        </p>
      </div>

      {/* Couleurs */}
      <section className="mb-16">
        <h2 className="mb-6 font-display text-2xl text-graphite">Palette</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {colors.map((color) => (
            <Card key={color.token} className="overflow-hidden p-0">
              <div
                className="h-20 border-b border-mist"
                style={{ backgroundColor: color.hex }}
              />
              <div className="p-4">
                <CardTitle>{color.name}</CardTitle>
                <CardDescription>
                  {color.hex} — {color.usage}
                </CardDescription>
              </div>
            </Card>
          ))}
        </div>
      </section>

      {/* Boutons */}
      <section className="mb-16">
        <h2 className="mb-6 font-display text-2xl text-graphite">Boutons</h2>
        <p className="mb-4 text-sm text-slate">Angles vifs — border-radius: 0</p>
        <div className="flex flex-wrap gap-4">
          <Button variant="primary">Primary</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="outline">Outline</Button>
          <Button variant="ghost">Ghost</Button>
          <Button variant="primary" size="sm">
            Small
          </Button>
          <Button variant="primary" size="lg">
            Large
          </Button>
          <Button variant="primary" disabled>
            Disabled
          </Button>
        </div>
      </section>

      {/* Cartes */}
      <section className="mb-16">
        <h2 className="mb-6 font-display text-2xl text-graphite">Cartes</h2>
        <p className="mb-4 text-sm text-slate">Border-radius asymétrique — 6px 0 0 0</p>
        <div className="grid gap-6 sm:grid-cols-2">
          <Card>
            <CardTitle>Carte standard</CardTitle>
            <CardDescription>
              Fond blanc, bordure Mist. Pas d&apos;ombres portées — profondeur par contraste.
            </CardDescription>
            <div className="mt-4 flex gap-2">
              <Badge>CSV</Badge>
              <Badge variant="ember">Santé</Badge>
            </div>
          </Card>
          <Card variant="ash">
            <CardTitle>Carte Ash</CardTitle>
            <CardDescription>Variante avec fond gris clair pour sections alternées.</CardDescription>
          </Card>
        </div>
      </section>

      {/* Inputs & Badges */}
      <section className="mb-16">
        <h2 className="mb-6 font-display text-2xl text-graphite">Formulaires & Badges</h2>
        <div className="grid gap-8 lg:grid-cols-2">
          <div className="space-y-4">
            <Input label="Recherche" placeholder="Mots-clés…" />
            <Input label="Email" type="email" placeholder="vous@exemple.gn" error="Email invalide" />
          </div>
          <div className="flex flex-wrap items-start gap-2">
            <Badge>Default</Badge>
            <Badge variant="ember">Ember</Badge>
            <Badge variant="brass">Brass</Badge>
            <Badge variant="outline">Outline</Badge>
          </div>
        </div>
      </section>

      {/* Typographie */}
      <section>
        <h2 className="mb-6 font-display text-2xl text-graphite">Typographie</h2>
        <div className="space-y-4 border border-mist p-8">
          <p className="font-display text-4xl text-graphite">Display — Space Grotesk 400</p>
          <p className="font-display text-2xl text-graphite">Titre section</p>
          <p className="text-base text-steel">
            Corps de texte — Inter. La transparence des données publiques est un levier de
            développement pour la République de Guinée.
          </p>
          <p className="text-sm text-slate">Métadonnées — Inter small, couleur Slate</p>
        </div>
      </section>
    </div>
  );
}
