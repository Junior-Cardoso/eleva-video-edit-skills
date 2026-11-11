import { loadFont as loadManrope } from "@remotion/google-fonts/Manrope";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";

// Fontes do Radar: Manrope (texto) e Unbounded (títulos). O render espera as fontes carregarem.
loadManrope("normal", { weights: ["400", "500", "600", "700", "800"], subsets: ["latin", "latin-ext"] });
loadUnbounded("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "latin-ext"] });
