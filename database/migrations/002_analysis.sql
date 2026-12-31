CREATE TABLE IF NOT EXISTS analysis_ig (
    id CHAR(36) NOT NULL,
    file_name VARCHAR(255) NOT NULL,

    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP NULL DEFAULT NULL,

    status ENUM('processing', 'done', 'error')
        NOT NULL DEFAULT 'processing',

    total_rows_reviewed INT UNSIGNED NOT NULL DEFAULT 0,
    total_sheets_analyzed INT UNSIGNED NOT NULL DEFAULT 0,
    total_findings INT UNSIGNED NOT NULL DEFAULT 0,

    result_file_path VARCHAR(500) NULL,

    PRIMARY KEY (id),

    INDEX idx_analysis_ig_status (status),
    INDEX idx_analysis_ig_started_at (started_at)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS analysis_sheets_ig (
    id INT AUTO_INCREMENT PRIMARY KEY,
    analysis_id CHAR(36) NOT NULL,

    sheet_name VARCHAR(128) NOT NULL,
    sheet_order INT UNSIGNED NOT NULL,

    rows_reviewed INT UNSIGNED NOT NULL DEFAULT 0,
    findings_count INT UNSIGNED NOT NULL DEFAULT 0,

    CONSTRAINT fk_analysis_sheets_ig_analysis
        FOREIGN KEY (analysis_id)
        REFERENCES analysis_ig(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_analysis_sheets_ig_order
        UNIQUE (analysis_id, sheet_order)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
