import fs from "node:fs";
import path from "node:path";
import { Config } from "@remotion/cli/config";
import { enableTailwind } from "@remotion/tailwind-v4";

// Projeto de render VERTICAL (/motion e /videomotion), em <base>/_ferramentas/remotion-reels.
// caminhos.json é gravado pelo primeiro_uso.py: {"sistema": "<base>/_sistema", "kit": "<base>/kit"}
const cfg = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), "caminhos.json"), "utf-8"));
// Componentes 16:9 do Radar Eleva (cópia de referência em _sistema/referencias/fixas/radar-youtube): só inspiração.
const RADAR = path.join(cfg.sistema, "referencias", "fixas", "radar-youtube");
const NM = path.resolve(process.cwd(), "node_modules");

Config.setVideoImageFormat("png");
Config.overrideWebpackConfig((config) => {
  const c = enableTailwind(config);
  return {
    ...c,
    resolve: {
      ...c.resolve,
      modules: [NM, "node_modules"],
      alias: {
        ...(c.resolve?.alias ?? {}),
        "@radar": RADAR,
        "@marca": path.join(cfg.kit, "marca"), // logos da marca no kit da pasta base
        // um React só (singleton)
        react: path.join(NM, "react"),
        "react-dom": path.join(NM, "react-dom"),
      },
    },
  };
});
