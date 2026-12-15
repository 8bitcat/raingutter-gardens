// PPO-varianternas skärmbilder (bonus 13): samma riktiga bilder som originalet (tools/shot.mjs --butik), i en annan
// ordning, till app/store/ppo-<variant>/<en|sv>/. Laddas upp med node app/tools/asc-ppo.mjs bilder.
//   node tools/ppo-bilder.mjs
// Originalets ordning (shot.mjs BUTIK): 1 regn, 2 blad, 3 vinst, 4 växthus, 5 stuprör, 6 karta.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.join(ROOT, 'app/store/skarmbilder');
export const VARIANTER = { vaxthus: [4, 1, 3, 2, 6, 5], stad: [6, 1, 5, 2, 4, 3] };
for (const [v, ordning] of Object.entries(VARIANTER)) for (const lang of ['en', 'sv']) {
  const ut = path.join(ROOT, 'app/store', `ppo-${v}`, lang);
  fs.rmSync(ut, { recursive: true, force: true }); fs.mkdirSync(ut, { recursive: true });
  let n = 0;
  for (const prefix of ['iphone69-', 'iphone65-', 'ipad-']) ordning.forEach((k, i) => {
    const f = path.join(SRC, lang, `${prefix}${k}.png`);
    if (!fs.existsSync(f)) throw new Error(`saknas: ${f} (kör node tools/shot.mjs --butik${lang === 'en' ? ' --en' : ''})`);
    fs.copyFileSync(f, path.join(ut, `${prefix}${i + 1}.png`)); n++;
  });
  console.log(`ppo-${v}/${lang}: ${n} bilder`);
}
