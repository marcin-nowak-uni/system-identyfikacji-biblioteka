-- LibraryQR - database schema
-- Source: SQLite schema export, 2026-12-10
-- Run on a new, empty database in auto-commit mode.
-- No sample or production data is included.

-- Connection settings: apply foreign_keys and busy_timeout to every connection.
PRAGMA foreign_keys = ON;
PRAGMA busy_timeout = 3000;
PRAGMA journal_mode = WAL;

BEGIN IMMEDIATE;

-- 1. Tables (parent tables first)

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    label TEXT NOT NULL
        CHECK (length(trim(label)) > 0),
    created_at_ms INTEGER NOT NULL,
    deactivated_at_ms INTEGER,
    CHECK (
        deactivated_at_ms IS NULL
        OR deactivated_at_ms >= created_at_ms
    )
);

CREATE TABLE qr_credentials (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    token_digest BLOB NOT NULL UNIQUE,
    issued_at_ms INTEGER NOT NULL,
    expires_at_ms INTEGER,
    revoked_at_ms INTEGER,
    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE RESTRICT,
    CHECK (
        typeof(token_digest) = 'blob'
        AND length(token_digest) = 32
    ),
    CHECK (
        expires_at_ms IS NULL
        OR expires_at_ms > issued_at_ms
    ),
    CHECK (
        revoked_at_ms IS NULL
        OR revoked_at_ms >= issued_at_ms
    )
);

CREATE TABLE identification_attempts (
    id TEXT PRIMARY KEY NOT NULL,
    credential_id INTEGER,
    occurred_at_ms INTEGER NOT NULL,
    outcome TEXT NOT NULL,
    FOREIGN KEY (credential_id)
        REFERENCES qr_credentials(id)
        ON DELETE RESTRICT,
    CHECK (
        outcome IN (
            'success',
            'unknown',
            'inactive',
            'expired',
            'unreadable'
        )
    ),
    CHECK (
        (outcome = 'success' AND credential_id IS NOT NULL)
        OR
        (outcome <> 'success' AND credential_id IS NULL)
    )
);

-- 2. Indexes

CREATE INDEX idx_qr_credentials_user_id
ON qr_credentials (user_id);

CREATE UNIQUE INDEX idx_qr_one_active_per_user
ON qr_credentials (user_id)
WHERE revoked_at_ms IS NULL;

CREATE INDEX idx_attempts_credential_time
ON identification_attempts (credential_id, occurred_at_ms);

CREATE INDEX idx_attempts_occurred_at
ON identification_attempts (occurred_at_ms, id);

-- 3. Reporting view

CREATE VIEW identification_events AS
SELECT
    ia.id AS attempt_id,
    u.id AS user_id,
    u.label AS user_label,
    qc.id AS credential_id,
    ia.occurred_at_ms
FROM identification_attempts ia
JOIN qr_credentials qc
    ON ia.credential_id = qc.id
JOIN users u
    ON qc.user_id = u.id
WHERE ia.outcome = 'success';

COMMIT;
