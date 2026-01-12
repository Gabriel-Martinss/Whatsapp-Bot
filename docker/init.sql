-- Extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==========================================
-- RAG / Vector Store Tables (LangChain PG)
-- ==========================================

-- Collections Table
CREATE TABLE IF NOT EXISTS langchain_pg_collection (
    name VARCHAR,
    cmetadata JSONB,
    uuid UUID NOT NULL DEFAULT uuid_generate_v4(),
    PRIMARY KEY (uuid)
);

-- Embeddings Table
CREATE TABLE IF NOT EXISTS langchain_pg_embedding (
    collection_id UUID,
    embedding vector,
    document VARCHAR,
    cmetadata JSONB,
    custom_id VARCHAR,
    uuid UUID NOT NULL DEFAULT uuid_generate_v4(),
    PRIMARY KEY (uuid),
    FOREIGN KEY(collection_id) REFERENCES langchain_pg_collection (uuid) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS ix_cmetadata_gin ON langchain_pg_embedding USING gin (cmetadata);


-- ==========================================
-- Business Domain Tables
-- ==========================================

-- 1. Document Management
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename VARCHAR NOT NULL,
    media_type VARCHAR NOT NULL DEFAULT 'text/plain',
    content TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);

-- 2. Chat History & Logic
CREATE TABLE IF NOT EXISTS chat_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chat_id VARCHAR NOT NULL UNIQUE, -- WhatsApp Phone Number
    contact_name VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR NOT NULL, -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    
    -- Telemetry
    tokens_prompt INT DEFAULT 0,
    tokens_completion INT DEFAULT 0,
    cost_usd DECIMAL(10, 6) DEFAULT 0,
    model_used VARCHAR,
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- 3. Telemetry & Events
CREATE TABLE IF NOT EXISTS system_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR NOT NULL,
    payload JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 4. Pricing Configuration
CREATE TABLE IF NOT EXISTS model_pricing (
    model_name VARCHAR PRIMARY KEY,
    price_per_1k_input DECIMAL(10, 6),
    price_per_1k_output DECIMAL(10, 6),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Initial Pricing Data (Upsert safely)
INSERT INTO model_pricing (model_name, price_per_1k_input, price_per_1k_output)
VALUES 
    ('gpt-3.5-turbo', 0.0005, 0.0015),
    ('gpt-4o', 0.0050, 0.0150)
ON CONFLICT (model_name) DO UPDATE 
SET price_per_1k_input = EXCLUDED.price_per_1k_input,
    price_per_1k_output = EXCLUDED.price_per_1k_output;
