-- =====================================================================
-- LeafDoc : 01_schema.sql  (database creation)
-- Target  : PostgreSQL 16     Matches Alembic revision 001_initial
-- =====================================================================
CREATE TYPE userrole     AS ENUM ('user', 'admin');
CREATE TYPE severitylevel AS ENUM ('Low', 'Medium', 'High');
CREATE TYPE feedbacktype AS ENUM ('Correct', 'Incorrect', 'Unsure');

CREATE TABLE users (
    id             SERIAL        PRIMARY KEY,
    username       VARCHAR(50)   NOT NULL,
    email          VARCHAR(100)  NOT NULL,
    password_hash  VARCHAR(255)  NOT NULL,
    full_name      VARCHAR(100),
    phone          VARCHAR(15),
    location       VARCHAR(100),
    role           userrole      NOT NULL DEFAULT 'user',
    is_active      BOOLEAN       DEFAULT TRUE,
    is_verified    BOOLEAN       DEFAULT FALSE,
    created_at     TIMESTAMPTZ   DEFAULT now(),
    updated_at     TIMESTAMPTZ,
    last_login     TIMESTAMPTZ
);
CREATE UNIQUE INDEX ix_users_username ON users (username);   -- alternate key
CREATE UNIQUE INDEX ix_users_email    ON users (email);      -- alternate key

CREATE TABLE crops (
    id               SERIAL       PRIMARY KEY,
    name             VARCHAR(80)  NOT NULL UNIQUE,           -- alternate key
    scientific_name  VARCHAR(120),
    family           VARCHAR(80),
    season           VARCHAR(50),
    origin_region    VARCHAR(80),
    description      TEXT,
    created_at       TIMESTAMPTZ  DEFAULT now()
);

CREATE TABLE diseases (
    id              SERIAL        PRIMARY KEY,
    crop_id         INTEGER       NOT NULL
                    REFERENCES crops (id) ON DELETE CASCADE,
    name            VARCHAR(150)  NOT NULL,
    class_label     VARCHAR(100)  NOT NULL,
    description     TEXT,
    cause           TEXT,
    symptoms        TEXT,
    treatment       TEXT,
    pesticide       VARCHAR(200),
    prevention      TEXT,
    severity_level  severitylevel DEFAULT 'Medium',
    image_sample    VARCHAR(255),
    is_healthy      BOOLEAN       DEFAULT FALSE,
    created_at      TIMESTAMPTZ   DEFAULT now(),
    updated_at      TIMESTAMPTZ
);
CREATE UNIQUE INDEX ix_diseases_class_label ON diseases (class_label);  -- alternate key
CREATE INDEX ix_diseases_crop_id ON diseases (crop_id);

CREATE TABLE predictions (
    id                SERIAL       PRIMARY KEY,
    user_id           INTEGER      NOT NULL
                      REFERENCES users (id)    ON DELETE CASCADE,
    disease_id        INTEGER
                      REFERENCES diseases (id) ON DELETE SET NULL,
    image_path        VARCHAR(255) NOT NULL,
    image_filename    VARCHAR(100) NOT NULL,
    confidence_score  DOUBLE PRECISION NOT NULL,
    top_predictions   TEXT,
    model_version     VARCHAR(20),
    processing_time   DOUBLE PRECISION,
    feedback          feedbacktype,
    notes             TEXT,
    predicted_at      TIMESTAMPTZ  DEFAULT now()
);
CREATE INDEX ix_predictions_user_id      ON predictions (user_id);
CREATE INDEX ix_predictions_disease_id   ON predictions (disease_id);
CREATE INDEX ix_predictions_predicted_at ON predictions (predicted_at DESC);
