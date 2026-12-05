"""Extrait les JSON Schemas autonomes de la spec OpenAPI et vérifie les exemples.

Usage : python3 -I scripts/build_schemas.py [--check]
  --check : échoue si schemas/ n'est pas à jour (utilisé en CI).
"""
import json, os, sys, yaml
from jsonschema import Draft202012Validator

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'openapi', 'social-engine.openapi.yaml')
OUT = os.path.join(ROOT, 'schemas')
TARGETS = [('BrandProfileCreate', 'brand-profile.schema.json'),
           ('PublishingJobRequest', 'publishing-job.schema.json'),
           ('PublishingJob', 'publishing-job-response.schema.json'),
           ('ErrorEnvelope', 'error.schema.json')]
EXAMPLES = [('PublishingJobRequest', 'ScheduleJobRequest'), ('PublishingJobRequest', 'PublishNowWithWebsite'),
            ('PublishingJobRequest', 'PublishNowHalomotPaz'), ('BrandBatchCreate', 'SevenBrandsCreate'),
            ('PublishingJob', 'ScheduledJobResponse'), ('PublishingJob', 'BlockedJobResponse')]

def rewrite(o):
    if isinstance(o, dict):
        return {k: (v.replace('#/components/schemas/', '#/$defs/') if k == '$ref' else rewrite(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [rewrite(x) for x in o]
    return o

def main():
    check = '--check' in sys.argv
    spec = yaml.safe_load(open(SPEC, encoding='utf-8'))
    defs = rewrite(spec['components']['schemas'])
    def standalone(name, fn):
        return {"$schema": "https://json-schema.org/draft/2020-12/schema",
                "$id": f"https://api.toodsuite.example/schemas/{fn}", "$ref": f"#/$defs/{name}", "$defs": defs}
    ok = True
    for sch, ex in EXAMPLES:
        errs = list(Draft202012Validator(standalone(sch, 'x')).iter_errors(spec['components']['examples'][ex]['value']))
        print(f"exemple {ex}: {'OK' if not errs else 'ÉCHEC'}")
        for e in errs[:10]:
            print('   ', list(e.absolute_path), e.message[:200]); ok = False
    for name, fn in TARGETS:
        content = json.dumps(standalone(name, fn), ensure_ascii=False, indent=2) + '\n'
        path = os.path.join(OUT, fn)
        if check:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != content:
                print(f"{fn} n'est pas à jour : lancer python3 -I scripts/build_schemas.py"); ok = False
        else:
            open(path, 'w', encoding='utf-8').write(content)
    sys.exit(0 if ok else 1)

main()
