-- An attempt is reserved before dispatch. Never store a phone number or audio.
CREATE TABLE IF NOT EXISTS callback_attempts (
  token TEXT PRIMARY KEY,
  owner TEXT NOT NULL REFERENCES sessions(owner) ON DELETE CASCADE,
  started REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS callback_time ON callback_attempts(started);
