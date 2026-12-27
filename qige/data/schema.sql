-- Initial schema for P0.2. Later phases add new tables through versioned migrations.

CREATE TABLE boxes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(trim(name)) > 0),
    color TEXT NOT NULL DEFAULT '#64748B',
    directory TEXT NOT NULL UNIQUE CHECK (length(trim(directory)) > 0),
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE items (
    id INTEGER PRIMARY KEY,
    box_id INTEGER NOT NULL REFERENCES boxes(id) ON DELETE RESTRICT,
    path TEXT NOT NULL CHECK (length(trim(path)) > 0),
    kind TEXT NOT NULL CHECK (length(trim(kind)) > 0),
    pinned INTEGER NOT NULL DEFAULT 0 CHECK (pinned IN (0, 1)),
    opened_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (box_id, path)
);

CREATE INDEX idx_items_recent ON items(box_id, opened_at DESC);

CREATE TABLE layouts (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(trim(name)) > 0),
    is_active INTEGER NOT NULL DEFAULT 0 CHECK (is_active IN (0, 1)),
    cols INTEGER NOT NULL DEFAULT 12 CHECK (cols > 0),
    rows INTEGER NOT NULL DEFAULT 16 CHECK (rows > 0),
    gap_x INTEGER NOT NULL DEFAULT 22 CHECK (gap_x >= 0),
    gap_y INTEGER NOT NULL DEFAULT 22 CHECK (gap_y >= 0),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE layout_widgets (
    layout_id INTEGER NOT NULL REFERENCES layouts(id) ON DELETE CASCADE,
    widget_id TEXT NOT NULL CHECK (length(trim(widget_id)) > 0),
    col INTEGER NOT NULL CHECK (col >= 1),
    row INTEGER NOT NULL CHECK (row >= 1),
    col_span INTEGER NOT NULL CHECK (col_span >= 1),
    row_span INTEGER NOT NULL CHECK (row_span >= 1),
    z_index INTEGER NOT NULL DEFAULT 0,
    config_json TEXT NOT NULL DEFAULT '{}',
    PRIMARY KEY (layout_id, widget_id)
);

CREATE TABLE undo_log (
    id INTEGER PRIMARY KEY,
    op TEXT NOT NULL CHECK (length(trim(op)) > 0),
    before_json TEXT NOT NULL,
    after_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
