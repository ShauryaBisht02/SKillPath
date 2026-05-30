-- ──────────────────────────────────────────────────────
--  SkillPath — MySQL Schema
--  Run once:  mysql -u root -p < database/schema.sql
-- ──────────────────────────────────────────────────────

CREATE DATABASE IF NOT EXISTS skillpath_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE skillpath_db;

-- Main roadmaps table
CREATE TABLE IF NOT EXISTS roadmaps (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    slug            VARCHAR(255) UNIQUE NOT NULL,
    goal            VARCHAR(500) NOT NULL,
    current_role    VARCHAR(255),
    current_skills  TEXT,
    timeframe       VARCHAR(100),
    focus_area      TEXT,
    roadmap_data    JSON NOT NULL,          -- full AI response stored as JSON
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_slug       (slug),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- View tracking (each time a roadmap is fetched by slug)
CREATE TABLE IF NOT EXISTS roadmap_views (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    roadmap_id      INT NOT NULL,
    viewed_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE,
    INDEX idx_roadmap_id (roadmap_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
