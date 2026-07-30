import { cn } from "@/lib/utils";
import { InputHTMLAttributes, forwardRef } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, id, ...props }, ref) => {
    const inputId = id ?? label?.toLowerCase().replace(/\s+/g, "-");

    return (
      <div className="flex flex-col gap-1.5">
        {label && (
          <label htmlFor={inputId} className="text-sm text-steel">
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={inputId}
          className={cn(
            "rounded-none border border-mist bg-canvas px-4 py-2.5 text-graphite",
            "placeholder:text-slate focus:border-ember focus:outline-none",
            error && "border-ember",
            className,
          )}
          {...props}
        />
        {error && <p className="text-xs text-ember">{error}</p>}
      </div>
    );
  },
);

Input.displayName = "Input";
