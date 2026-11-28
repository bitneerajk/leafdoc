-- =====================================================================
-- LeafDoc : 02_hardening.sql  (constraints, views, roles, GRANT/REVOKE)
-- Run AFTER 01_schema.sql as a PostgreSQL superuser.
-- NOTE: these statements are NOT yet part of the Alembic migration.
-- =====================================================================

-- ---- A. Value constraints and ranges ---------------------------------
ALTER TABLE predictions
    ADD CONSTRAINT ck_pred_confidence CHECK (confidence_score BETWEEN 0 AND 1),
    ADD CONSTRAINT ck_pred_proctime   CHECK (processing_time IS NULL OR processing_time >= 0);
ALTER TABLE users
    ADD CONSTRAINT ck_users_email CHECK (email LIKE '%_@_%._%'),
    ADD CONSTRAINT ck_users_uname CHECK (char_length(username) >= 3);

-- ---- B. Views (least-privilege access paths) -------------------------
-- password_hash is deliberately absent from this view
CREATE VIEW v_user_public AS
    SELECT id, username, email, full_name, location, role,
           is_active, is_verified, created_at, last_login
    FROM   users;

CREATE VIEW v_prediction_history AS
    SELECT p.id, p.user_id, p.image_filename, p.confidence_score,
           p.model_version, p.feedback, p.predicted_at,
           d.name AS disease_name, d.severity_level, d.is_healthy,
           c.name AS crop_name
    FROM   predictions p
    LEFT JOIN diseases d ON d.id = p.disease_id
    LEFT JOIN crops    c ON c.id = d.crop_id;

CREATE VIEW v_disease_stats AS
    SELECT d.id AS disease_id, d.name AS disease_name, c.name AS crop_name,
           count(p.id)                       AS total_predictions,
           round(avg(p.confidence_score)::numeric, 4) AS avg_confidence
    FROM   diseases d
    JOIN   crops c ON c.id = d.crop_id
    LEFT JOIN predictions p ON p.disease_id = d.id
    GROUP  BY d.id, d.name, c.name;

-- ---- C. Roles --------------------------------------------------------
CREATE ROLE leafdoc_owner    NOLOGIN;                      -- owns objects
CREATE ROLE leafdoc_app      LOGIN PASSWORD 'CHANGE_ME_app'   NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE ROLE leafdoc_readonly LOGIN PASSWORD 'CHANGE_ME_ro'    NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE ROLE leafdoc_admin    LOGIN PASSWORD 'CHANGE_ME_admin' NOSUPERUSER NOCREATEDB NOCREATEROLE;

ALTER TABLE users       OWNER TO leafdoc_owner;
ALTER TABLE crops       OWNER TO leafdoc_owner;
ALTER TABLE diseases    OWNER TO leafdoc_owner;
ALTER TABLE predictions OWNER TO leafdoc_owner;
ALTER VIEW  v_user_public       OWNER TO leafdoc_owner;
ALTER VIEW  v_prediction_history OWNER TO leafdoc_owner;
ALTER VIEW  v_disease_stats     OWNER TO leafdoc_owner;

-- ---- D. REVOKE everything, then GRANT only what is needed ------------
REVOKE ALL ON ALL TABLES    IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

-- application role: DML only, no DDL, no TRUNCATE
GRANT USAGE ON SCHEMA public TO leafdoc_app, leafdoc_readonly, leafdoc_admin;
GRANT SELECT, INSERT, UPDATE ON users       TO leafdoc_app;
GRANT SELECT                 ON crops       TO leafdoc_app;
GRANT SELECT                 ON diseases    TO leafdoc_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON predictions TO leafdoc_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO leafdoc_app;

-- admin role: manages the disease knowledge base
GRANT SELECT, INSERT, UPDATE, DELETE ON crops, diseases TO leafdoc_admin;
GRANT SELECT ON users, predictions TO leafdoc_admin;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO leafdoc_admin;

-- read-only role (reporting / auditing): views only, never the base users table
GRANT SELECT ON v_user_public, v_prediction_history, v_disease_stats TO leafdoc_readonly;
GRANT SELECT ON crops, diseases TO leafdoc_readonly;

-- ---- E. Withdraw a right (example of REVOKE on a single privilege) ---
REVOKE DELETE ON predictions FROM leafdoc_app;
GRANT  DELETE ON predictions TO   leafdoc_app;   -- re-granted: users may delete own history
