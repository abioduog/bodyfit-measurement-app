-- BodyFit Database Initialization
-- Nigerian Body Measurement Platform

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable UUID generation
SELECT uuid_generate_v4();

-- Basic health check
SELECT 'BodyFit Database Ready' as status;
