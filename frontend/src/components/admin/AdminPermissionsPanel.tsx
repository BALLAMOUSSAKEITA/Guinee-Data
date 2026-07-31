import { PermissionsMatrix } from "@/lib/moderation";

export function AdminPermissionsPanel({ matrix }: { matrix: PermissionsMatrix }) {
  return (
    <div>
      <h1 className="font-display text-3xl text-graphite">Matrice des permissions</h1>
      <p className="mt-2 text-steel">Rôles plateforme × permissions granulaires</p>

      <div className="mt-8 overflow-x-auto">
        <table className="w-full min-w-[600px] text-sm">
          <thead>
            <tr className="bg-ash text-steel">
              <th className="p-3 text-left">Permission</th>
              {matrix.roles.map((role) => (
                <th key={role} className="p-3 text-center capitalize">{role}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {matrix.permissions.map((perm) => (
              <tr key={perm} className="border-b border-mist">
                <td className="p-3 font-mono text-xs text-graphite">{perm}</td>
                {matrix.roles.map((role) => (
                  <td key={role} className="p-3 text-center">
                    {matrix.matrix[role]?.includes(perm) ? (
                      <span className="text-ember">✓</span>
                    ) : (
                      <span className="text-mist">—</span>
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
