import fs from "node:fs";
import path from "node:path";
import { Config } from "@remotion/cli/config";
import { enableTailwind } from "@remotion/tailwind-v4";

// caminhos.json é gravado pelo primeiro_uso.py: {"sistema": "<base>/_sistema", "kit": "<base>/kit"}
const cfg = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), "caminhos.json"), "utf-8"));
const BASE = path.join(cfg.sistema, "remotion-base", "src", "base"); // peças do formato (versionadas no GitHub)
const KIT = path.join(cfg.kit, "componentes"); // componentes aprovados (crescem a cada vídeo)
const VINHETAS = path.join(cfg.sistema, "remotion-base", "src", "vinhetas"); // abertura e encerramento da marca (código)
const CUTS = path.join(cfg.sistema, "remotion-base", "src", "cuts"); // legenda dos cortes verticais (/editcuts)
const NM = path.resolve(process.cwd(), "node_modules");

Config.setVideoImageFormat("png");
Config.overrideWebpackConfig((config) => {
  const c = enableTailwind(config);
  return {
    ...c,
    resolve: {
      ...c.resolve,
      // peças (_sistema) e kit ficam fora desta pasta: os pacotes deles vêm SEMPRE deste node_modules
      modules: [NM, "node_modules"],
      alias: {
        ...(c.resolve?.alias ?? {}),
        "@base": BASE,
        "@kit": KIT,
        "@vinhetas": VINHETAS,
        "@cuts": CUTS,
        // um React só (singleton)
        react: path.join(NM, "react"),
        "react-dom": path.join(NM, "react-dom"),
      },
    },
  };
});
