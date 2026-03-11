CREATE INDEX idx_analysis_order 
ON analysis_sheets_ig (analysis_id, `order`);

CREATE INDEX idx_analysis_sheets_analysis 
ON analysis_sheets_ig (analysis_id);