-- Liste d'attente du service hébergé ToodSuite. Une ligne par adresse (email_hash unique).
CREATE TABLE IF NOT EXISTS waitlist (
  id          TEXT PRIMARY KEY,
  email_hash  TEXT NOT NULL UNIQUE,
  email       TEXT NOT NULL,
  role        TEXT NOT NULL,
  locales     TEXT NOT NULL DEFAULT '[]',
  message     TEXT NOT NULL DEFAULT '',
  consent_at  TEXT NOT NULL,
  created_at  TEXT NOT NULL
);
