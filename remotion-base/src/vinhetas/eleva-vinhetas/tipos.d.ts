// Permite importar imagens e áudios direto (o Remotion empacota pelo webpack).
declare module "*.png" { const src: string; export default src; }
declare module "*.wav" { const src: string; export default src; }
