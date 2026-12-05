import { Validator, type OutputUnit } from '@cfworker/json-schema';
import brandSchema from '../../../schemas/brand-profile.schema.json';
import jobSchema from '../../../schemas/publishing-job.schema.json';

// @cfworker/json-schema n'utilise ni eval ni new Function : compatible Workers.
const jobValidator = new Validator(jobSchema as object, '2020-12', false);
const brandValidator = new Validator(brandSchema as object, '2020-12', false);

export interface SchemaIssue { field: string; issue: string }

function toIssues(errors: OutputUnit[]): SchemaIssue[] {
  // On garde les erreurs feuilles (les plus parlantes) et on déduplique.
  const seen = new Set<string>();
  const out: SchemaIssue[] = [];
  for (const e of errors) {
    if (e.keyword === '$ref' || e.keyword === 'properties' || e.keyword === 'allOf' || e.keyword === 'items' || e.keyword === 'if' || e.keyword === 'then') continue;
    const field = e.instanceLocation.replace(/^#\/?/, '').replace(/\//g, '.') || '(racine)';
    const key = `${field}|${e.error}`;
    if (!seen.has(key)) { seen.add(key); out.push({ field, issue: e.error }); }
  }
  return out.slice(0, 20);
}

export function validateJobRequest(body: unknown): SchemaIssue[] {
  const r = jobValidator.validate(body);
  return r.valid ? [] : toIssues(r.errors);
}

export function validateBrand(body: unknown): SchemaIssue[] {
  const r = brandValidator.validate(body);
  return r.valid ? [] : toIssues(r.errors);
}
