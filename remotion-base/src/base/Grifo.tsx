import type { ReactNode } from "react";
import { useCurrentFrame } from "remotion";
import { prog } from "./anim";

/**
 * Grifo Eleva: degradê coral→rosa que varre da esquerda para a direita (background-size 0%→100%)
 * no frame `em` (a palavra sendo dita), em `dur` frames (500 ms = 15 f). Quebra de linha preservada.
 */
export function Grifo({ children, em, dur = 15 }: { children: ReactNode; em: number; dur?: number }) {
  const f = useCurrentFrame();
  const p = prog(f, em, dur);
  return (
    <mark style={{
      color: "inherit", padding: "0 0.12em", borderRadius: 6, backgroundColor: "transparent",
      backgroundImage: "linear-gradient(110deg, color-mix(in oklab, var(--brand-coral) 75%, transparent), color-mix(in oklab, var(--brand-platform-pink) 65%, transparent))",
      backgroundRepeat: "no-repeat", backgroundSize: `${Math.round(p * 1000) / 10}% 100%`,
      boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone",
    }}>
      {children}
    </mark>
  );
}
