import test from "node:test";
import assert from "node:assert/strict";
import worker from "../worker.js";

function fakeBucket() {
  const calls = { head: [], get: [] };
  const make = (key, range) => ({
    size: 1000,
    httpEtag: '"abc"',
    body: "BODY",
    range,
    writeHttpMetadata() {},
  });
  return {
    calls,
    async head(key) {
      calls.head.push(key);
      return key === "public/fr/001/audio.mp3" ? make(key) : null;
    },
    async get(key, opts) {
      calls.get.push(key);
      if (key !== "public/fr/001/audio.mp3") return null;
      return make(key, opts && opts.range ? { offset: 0, length: 101 } : undefined);
    },
  };
}

const req = (path, init) => new Request(`https://media.example/${path}`, init);

test("un chemin hors public/ n'est jamais servi", async () => {
  const bucket = fakeBucket();
  const res = await worker.fetch(req("private/state/fr/003.json"), { HALOMOT_BUCKET: bucket });
  assert.equal(res.status, 404);
  assert.deepEqual(bucket.calls.get, ["public/private/state/fr/003.json"]);
});

test("les chemins avec .. sont refusés sans toucher au bucket", async () => {
  const bucket = fakeBucket();
  const fake = { method: "GET", url: "https://media.example/a/..%2f..%2fx", headers: new Headers() };
  const res = await worker.fetch(fake, { HALOMOT_BUCKET: bucket });
  assert.equal(res.status, 404);
  assert.equal(bucket.calls.get.length + bucket.calls.head.length, 0);
});

test("chemins encodés ou détournés : jamais servis, jamais de lecture du bucket", async () => {
  const attempts = [
    "..%2fprivate%2fstate%2ffr%2f003.json",
    "%2e%2e/private/state/fr/003.json",
    "%252e%252e/private/state/fr/003.json",
    "fr/001/..%5c..%5cprivate/state.json",
    "fr/001/audio.mp3%00.json",
    "fr//001/audio.mp3",
    "private/state/fr/003.json",
    "%70rivate/state/fr/003.json",
  ];
  for (const p of attempts) {
    const bucket = fakeBucket();
    const fake = { method: "GET", url: `https://media.example/${p}`, headers: new Headers() };
    const res = await worker.fetch(fake, { HALOMOT_BUCKET: bucket });
    assert.equal(res.status, 404, p);
    for (const k of [...bucket.calls.get, ...bucket.calls.head]) {
      // Invariant : toute clé lue est sous public/ (un objet "public/private/..." n'existe pas et reste inoffensif).
      assert.ok(k.startsWith("public/"), `clé hors public/ : ${k} (${p})`);
      assert.ok(!k.includes(".."), `remontée de dossier : ${k} (${p})`);
    }
  }
});

test("HEAD sans Range utilise head() et renvoie 200", async () => {
  const bucket = fakeBucket();
  const res = await worker.fetch(req("fr/001/audio.mp3", { method: "HEAD" }), { HALOMOT_BUCKET: bucket });
  assert.equal(res.status, 200);
  assert.equal(bucket.calls.head.length, 1);
  assert.equal(bucket.calls.get.length, 0);
  assert.equal(res.headers.get("Accept-Ranges"), "bytes");
});

test("Range renvoie 206 avec Content-Range", async () => {
  const bucket = fakeBucket();
  const res = await worker.fetch(
    req("fr/001/audio.mp3", { headers: { Range: "bytes=0-100" } }),
    { HALOMOT_BUCKET: bucket }
  );
  assert.equal(res.status, 206);
  assert.equal(res.headers.get("Content-Range"), "bytes 0-100/1000");
});

test("les méthodes autres que GET/HEAD sont refusées", async () => {
  const res = await worker.fetch(req("fr/001/audio.mp3", { method: "POST" }), { HALOMOT_BUCKET: fakeBucket() });
  assert.equal(res.status, 405);
});
