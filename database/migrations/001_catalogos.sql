CREATE TABLE IF NOT EXISTS areas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    last_sent TIMESTAMP NULL DEFAULT NULL,
    total_shipments INT NOT NULL DEFAULT 0,

    CONSTRAINT uq_areas_name UNIQUE (name)
) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS areas_producers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    area_id INT NULL,
    name VARCHAR(128) NULL,

    CONSTRAINT fk_areas_producers_area
        FOREIGN KEY (area_id)
        REFERENCES areas(id),

    CONSTRAINT uq_area_producer_name
        UNIQUE (area_id, name),

    INDEX idx_areas_producers_area_id (area_id)
) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;
