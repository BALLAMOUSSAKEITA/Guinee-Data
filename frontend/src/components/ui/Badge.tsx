import { cn } from "@/lib/utils";
import { HTMLAttributes } from "react";

type BadgeVariant = "default" | "ember" | "brass" | "outline";

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
}

const variants: Record<BadgeVariant, string> = {
  default: "bg-ash text-steel",
  ember: "bg-ember/10 text-ember",
  brass: "bg-brass/10 text-brass",
  outline: "border border-mist bg-transparent text-slate",
};

export function Badge({ className, variant = "default", children, ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-0.5 text-xs font-medium",
        "rounded-none",
        variants[variant],
        className,
      )}
      {...props}
    >
      {children}
    </span>
  );
}
