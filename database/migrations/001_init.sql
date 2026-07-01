CREATE TABLE IF NOT EXISTS areas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(128) UNIQUE NOT NULL,
    last_sent TIMESTAMP NULL DEFAULT NULL,
    total_shipments INT DEFAULT 0
);


CREATE TABLE IF NOT EXISTS areas_producers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    area_id INT,
    name VARCHAR(128),

    FOREIGN KEY (area_id) REFERENCES areas(id),
    INDEX(area_id),
    UNIQUE(area_id, name)
);

CREATE TABLE IF NOT EXISTS analysis_ig (
    id CHAR(36) PRIMARY KEY,
    area_id INT,
    file VARCHAR(128),
    row_count INT COMMENT 'numero de registros',
    error_count INT COMMENT 'observaciones detectadas',
    status ENUM('processing','done','error'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP NULL,

    FOREIGN KEY (area_id) REFERENCES areas(id),
    INDEX(area_id),
    INDEX(status),
    INDEX(created_at)
);


CREATE TABLE IF NOT EXISTS analysis_sheets_ig (
    id INT AUTO_INCREMENT PRIMARY KEY,
    analysis_id CHAR(36),
    area_producer_id INT,
    row_count INT,
    error_count INT,

    FOREIGN KEY (analysis_id) REFERENCES analysis_ig(id),
    FOREIGN KEY (area_producer_id) REFERENCES areas_producers(id),

    INDEX(analysis_id),
    INDEX(area_producer_id)
);