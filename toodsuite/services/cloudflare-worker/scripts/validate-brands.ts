// Validates brands/*.json against schemas/brand-profile.schema.json and checks the
// isolation rules beyond the schema (R2 prefix, uniqueness, file name).
import { readdirSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validateBrand } from '../src/validation';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const dir = join(root, 'brands');
let failed = false;
const ids = new Set<string>();
for (const f of readdirSync(dir).filter((x) => x.endsWith('.json')).sort()) {
  const brand = JSON.parse(readFileSync(join(dir, f), 'utf8'));
  const issues = validateBrand(brand).map((i) => `${i.field}: ${i.issue}`);
  const expectedFile = `${String(brand.brand_id).replace(/^brd_/, '').replace(/_/g, '-')}.json`;
  if (f !== expectedFile) issues.push(`nom de fichier attendu : ${expectedFile}`);
  if (brand.storage?.prefix && brand.storage.prefix !== `${brand.brand_id}/`) issues.push(`storage.prefix doit valoir ${brand.brand_id}/`);
  if (ids.has(brand.brand_id)) issues.push('brand_id en double');
  ids.add(brand.brand_id);
  const draft = (brand.to_confirm ?? []).length > 0;
  console.log(`${issues.length ? '✗' : '✓'} ${f}${draft ? `  (draft: ${brand.to_confirm.join(', ')})` : ''}`);
  for (const i of issues) console.log(`    ${i}`);
  if (issues.length) failed = true;
}
process.exit(failed ? 1 : 0);
