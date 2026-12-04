-- =============================================================
-- AquaPriority — Smart Emergency Water Distribution & Shortage
-- Management System : Database Schema (SQLite)
-- Owned by: Mayank (W1). All agents must follow this exactly.
-- =============================================================

PRAGMA foreign_keys = ON;

-- -------------------------------------------------------------
-- Users: residents, tanker operators, municipal admins
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,              -- werkzeug pbkdf2 hash
    role          TEXT    NOT NULL CHECK (role IN ('resident', 'operator', 'admin')),
    full_name     TEXT    NOT NULL,
    locality_id   INTEGER REFERENCES localities(id),   -- residents only
    phone         TEXT,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- -------------------------------------------------------------
-- 10 Mangaluru localities (seed data)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS localities (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    ward        TEXT    NOT NULL,
    population  INTEGER NOT NULL,               -- people served
    severity    REAL    NOT NULL DEFAULT 5.0    -- baseline severity 0-10
);

-- -------------------------------------------------------------
-- Fleet registry: 3 tankers (3,000 / 6,000 / 10,000 L)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tankers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    reg_no        TEXT    NOT NULL UNIQUE,
    capacity_l    INTEGER NOT NULL CHECK (capacity_l > 0),
    status        TEXT    NOT NULL DEFAULT 'available'
                    CHECK (status IN ('available', 'assigned', 'maintenance')),
    driver_name   TEXT,
    base_node     TEXT    NOT NULL DEFAULT 'depot'   -- graph node id
);

-- -------------------------------------------------------------
-- Shortage requests (FIFO intake queue + max-heap ranking)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS requests (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id            INTEGER NOT NULL REFERENCES users(id),
    locality_id        INTEGER NOT NULL REFERENCES localities(id),
    household_size     INTEGER NOT NULL CHECK (household_size >= 1),
    required_volume_l  INTEGER NOT NULL CHECK (required_volume_l > 0),
    days_without_supply INTEGER NOT NULL DEFAULT 0 CHECK (days_without_supply >= 0),
    storage_remaining_l INTEGER NOT NULL DEFAULT 0 CHECK (storage_remaining_l >= 0),
    vulnerability      TEXT    NOT NULL DEFAULT 'none'
                           CHECK (vulnerability IN
                                  ('none', 'elderly', 'children', 'medical', 'institution')),
    severity           REAL    NOT NULL DEFAULT 5.0,   -- 0-10, derived on submit
    wait_hours         REAL    NOT NULL DEFAULT 0.0,   -- hours since submission
    population_served  INTEGER NOT NULL DEFAULT 1,     -- affected people
    priority_score     REAL,                            -- computed by max heap
    status             TEXT    NOT NULL DEFAULT 'requested'
                           CHECK (status IN
                                  ('requested', 'prioritized', 'allocated',
                                   'dispatched', 'en_route', 'fulfilled', 'partial')),
    created_at         TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at         TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- -------------------------------------------------------------
-- Deliveries: status lifecycle
-- Requested -> Prioritized -> Dispatched -> En route -> Fulfilled
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS deliveries (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id         INTEGER NOT NULL REFERENCES requests(id),
    tanker_id          INTEGER NOT NULL REFERENCES tankers(id),
    operator_id        INTEGER REFERENCES users(id),
    planned_volume_l   INTEGER NOT NULL,
    allocated_volume_l INTEGER NOT NULL,          -- may be < planned (partial)
    status             TEXT    NOT NULL DEFAULT 'prioritized'
                           CHECK (status IN
                                  ('prioritized', 'dispatched', 'en_route',
                                   'fulfilled')),
    route_path         TEXT,                       -- comma-separated graph nodes
    route_distance_km  REAL,
    actual_volume_l    INTEGER,                    -- recorded on delivery
    confirmed_by       TEXT,                       -- recipient confirmation
    assigned_at        TEXT    NOT NULL DEFAULT (datetime('now')),
    dispatched_at      TEXT,
    en_route_at        TEXT,
    delivered_at       TEXT
);

-- -------------------------------------------------------------
-- Append-only audit log (linked list semantics: append only,
-- never UPDATE, never DELETE)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id  INTEGER REFERENCES requests(id),
    delivery_id INTEGER REFERENCES deliveries(id),
    event       TEXT    NOT NULL,   -- e.g. 'submitted', 'prioritized', 'allocated'
    detail      TEXT,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_requests_status   ON requests(status);
CREATE INDEX IF NOT EXISTS idx_requests_created  ON requests(created_at);
CREATE INDEX IF NOT EXISTS idx_deliveries_status ON deliveries(status);
CREATE INDEX IF NOT EXISTS idx_audit_request     ON audit_log(request_id);
CREATE INDEX IF NOT EXISTS idx_audit_time        ON audit_log(created_at);
