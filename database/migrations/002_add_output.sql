ALTER TABLE analysis_ig
ADD COLUMN output_path VARCHAR(255);

ALTER TABLE analysis_sheets_ig
ADD COLUMN sheet_name VARCHAR(128),
ADD COLUMN `order` INT,
ADD COLUMN report JSON;