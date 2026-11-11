/**
 * Assets de vídeo YouTube — leia ./README.md e ./animacoes.ts (manifesto por id:
 * contexto, quando usar, entrada/saída e duração) antes de animar.
 */
import { useLayoutEffect, useRef, useState, type ReactNode } from "react";

/** Tela fixa 1920×1080, reduzida proporcionalmente para caber na largura disponível. */
export function Palco16x9({ id, fundo, children }: { id: string; fundo: string; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const [k, setK] = useState(0.5);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setK(el.clientWidth / 1920));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return (
    <div ref={ref} className="relative w-full overflow-hidden rounded-xl border border-border" style={{ aspectRatio: "16 / 9" }}>
      <div
        id={id}
        className="absolute left-0 top-0 origin-top-left overflow-hidden bg-background text-foreground"
        style={{ width: 1920, height: 1080, transform: `scale(${k})` }}
      >
        <img src={fundo} alt="Drebes Jr. falando para a câmera no escritório" className="absolute inset-0 h-full w-full object-cover" width={1920} height={1080} />
        <div className="pointer-events-none absolute inset-0" style={{ background: "linear-gradient(90deg, oklch(0 0 0 / 55%) 0%, transparent 38%, transparent 70%, oklch(0 0 0 / 25%) 100%), linear-gradient(0deg, oklch(0 0 0 / 60%) 0%, transparent 22%)" }} />
        {children}
      </div>
    </div>
  );
}

export const vidro = "border border-[oklch(1_0_0/12%)] bg-[oklch(0.14_0_0/55%)] backdrop-blur-xl shadow-[0_20px_60px_-20px_oklch(0_0_0/70%)]";
