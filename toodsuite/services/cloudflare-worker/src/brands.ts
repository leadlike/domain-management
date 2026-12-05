// Registre des marques, embarqué au build depuis brands/*.json (source de vérité : Git).
import halomotpaz from '../../../brands/halomotpaz.json';
import jerusalaime from '../../../brands/jerusalaime.json';
import leadlikeCoIl from '../../../brands/leadlike-co-il.json';
import leadlikeFr from '../../../brands/leadlike-fr.json';
import metaktechCoIl from '../../../brands/metaktech-co-il.json';
import pharmaciePrivee from '../../../brands/pharmacie-privee.json';
import webschoolOrgIl from '../../../brands/webschool-org-il.json';
import type { BrandProfile } from './types';

/** Entité → marques. À déplacer dans un fichier versionné quand il y aura plus d'une entité. */
export const ENTITIES: Record<string, string[]> = {
  ent_multi_brands_core: [
    'brd_leadlike_fr', 'brd_leadlike_co_il', 'brd_metaktech_co_il', 'brd_webschool_org_il',
    'brd_halomotpaz', 'brd_jerusalaime', 'brd_pharmacie_privee',
  ],
};

const ALL = [leadlikeFr, leadlikeCoIl, metaktechCoIl, webschoolOrgIl, halomotpaz, jerusalaime, pharmaciePrivee] as unknown as BrandProfile[];

export const BRANDS: ReadonlyMap<string, BrandProfile> = new Map(ALL.map((b) => [b.brand_id, Object.freeze(b)]));

export function entityOf(brandId: string): string | undefined {
  return Object.entries(ENTITIES).find(([, ids]) => ids.includes(brandId))?.[0];
}

/** Une marque avec des champs `to_confirm` est en brouillon et ne peut pas publier. */
export function brandStatus(b: BrandProfile): 'draft' | 'active' {
  return b.to_confirm && b.to_confirm.length > 0 ? 'draft' : 'active';
}
