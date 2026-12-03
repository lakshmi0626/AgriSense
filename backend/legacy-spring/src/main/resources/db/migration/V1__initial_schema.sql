CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TABLE users (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), full_name VARCHAR(120) NOT NULL,
 email VARCHAR(180) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
 role VARCHAR(30) NOT NULL CHECK (role IN ('FARMER','AGRICULTURE_EXPERT','ADMIN')),
 preferred_language VARCHAR(5) NOT NULL DEFAULT 'en', active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now(), deleted_at TIMESTAMPTZ
);
INSERT INTO users(id,full_name,email,password_hash,role,preferred_language) VALUES ('00000000-0000-0000-0000-000000000001','AgriSense Demo Farmer','demo-farmer@agrisense.local','!BOOTSTRAP_DISABLED!','FARMER','en');
CREATE TABLE farmer_profiles (user_id UUID PRIMARY KEY REFERENCES users(id), phone VARCHAR(30), district VARCHAR(100), state VARCHAR(100) DEFAULT 'Andhra Pradesh');
CREATE TABLE expert_profiles (user_id UUID PRIMARY KEY REFERENCES users(id), specialization VARCHAR(180), verified BOOLEAN NOT NULL DEFAULT FALSE, bio TEXT);
CREATE TABLE farms (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farmer_id UUID NOT NULL REFERENCES users(id),
 name VARCHAR(120) NOT NULL, location VARCHAR(180) NOT NULL, area_acres NUMERIC(10,2) NOT NULL CHECK(area_acres>0),
 primary_crop VARCHAR(80), soil_type VARCHAR(80), created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now(), deleted_at TIMESTAMPTZ
);
CREATE INDEX idx_farms_farmer ON farms(farmer_id);
CREATE TABLE crops (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), name VARCHAR(100) NOT NULL UNIQUE, local_name VARCHAR(100), season VARCHAR(60));
INSERT INTO crops(name,local_name,season) VALUES ('Rice','వరి','Kharif/Rabi'),('Cotton','పత్తి','Kharif'),('Chilli','మిరప','Kharif/Rabi'),('Maize','మొక్కజొన్న','Kharif/Rabi'),('Groundnut','వేరుశెనగ','Kharif/Rabi');
CREATE TABLE farm_crops (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farm_id UUID NOT NULL REFERENCES farms(id), crop_id UUID NOT NULL REFERENCES crops(id), growth_stage VARCHAR(80), sowing_date DATE);
CREATE TABLE soil_records (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farm_id UUID NOT NULL REFERENCES farms(id), nitrogen NUMERIC, phosphorus NUMERIC, potassium NUMERIC, ph NUMERIC(4,2), tested_at DATE, source VARCHAR(100));
CREATE TABLE weather_records (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farm_id UUID NOT NULL REFERENCES farms(id), temperature NUMERIC, humidity NUMERIC, rainfall NUMERIC, observed_at TIMESTAMPTZ NOT NULL, provider VARCHAR(100));
CREATE TABLE crop_recommendations (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farmer_id UUID REFERENCES users(id), farm_id UUID REFERENCES farms(id), input_data JSONB NOT NULL, result JSONB NOT NULL, model_version VARCHAR(80), created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE disease_catalog (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), crop_name VARCHAR(100), disease_name VARCHAR(120) NOT NULL, symptoms TEXT, verified_source TEXT);
CREATE TABLE uploaded_files (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), owner_id UUID NOT NULL REFERENCES users(id), storage_key TEXT NOT NULL, content_type VARCHAR(100), size_bytes BIGINT, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE image_analyses (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farmer_id UUID NOT NULL REFERENCES users(id), file_id UUID REFERENCES uploaded_files(id), crop_name VARCHAR(100), result JSONB NOT NULL, status VARCHAR(40) NOT NULL, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE voice_sessions (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), user_id UUID NOT NULL REFERENCES users(id), language VARCHAR(5), created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE voice_messages (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), session_id UUID NOT NULL REFERENCES voice_sessions(id), direction VARCHAR(10), transcript TEXT, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE consultations (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farmer_id UUID NOT NULL REFERENCES users(id), expert_id UUID REFERENCES users(id), topic VARCHAR(150) NOT NULL, details TEXT NOT NULL, status VARCHAR(30) NOT NULL DEFAULT 'PENDING', created_at TIMESTAMPTZ DEFAULT now(), updated_at TIMESTAMPTZ DEFAULT now());
CREATE INDEX idx_consultations_status ON consultations(status);
CREATE TABLE consultation_messages (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), consultation_id UUID NOT NULL REFERENCES consultations(id), sender_id UUID NOT NULL REFERENCES users(id), body TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE calls (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), consultation_id UUID NOT NULL REFERENCES consultations(id), status VARCHAR(30) NOT NULL, started_at TIMESTAMPTZ, ended_at TIMESTAMPTZ);
CREATE TABLE expert_availability (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), expert_id UUID NOT NULL REFERENCES users(id), weekday SMALLINT, start_time TIME, end_time TIME);
CREATE TABLE irrigation_plans (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farm_id UUID NOT NULL REFERENCES farms(id), crop VARCHAR(100), growth_stage VARCHAR(80), notes TEXT, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE fertilizer_recommendations (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), farm_id UUID NOT NULL REFERENCES farms(id), crop VARCHAR(100), soil_record_id UUID REFERENCES soil_records(id), guidance TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE market_prices (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), crop VARCHAR(100) NOT NULL, market VARCHAR(150), min_price NUMERIC, max_price NUMERIC, modal_price NUMERIC, currency VARCHAR(8) DEFAULT 'INR', observed_on DATE, provider VARCHAR(100));
CREATE TABLE government_schemes (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), name VARCHAR(180) NOT NULL, description TEXT, official_url TEXT, last_verified DATE);
CREATE TABLE notifications (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), user_id UUID NOT NULL REFERENCES users(id), title VARCHAR(180), body TEXT, read_at TIMESTAMPTZ, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE refresh_tokens (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), user_id UUID NOT NULL REFERENCES users(id), token_hash VARCHAR(255) NOT NULL, expires_at TIMESTAMPTZ NOT NULL, revoked_at TIMESTAMPTZ);
CREATE TABLE audit_logs (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), actor_id UUID REFERENCES users(id), action VARCHAR(120) NOT NULL, entity_type VARCHAR(100), entity_id UUID, metadata JSONB, created_at TIMESTAMPTZ DEFAULT now());
CREATE TABLE knowledge_articles (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), title VARCHAR(200), body TEXT, language VARCHAR(5), reviewed BOOLEAN DEFAULT FALSE);
CREATE TABLE knowledge_sources (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), article_id UUID REFERENCES knowledge_articles(id), title VARCHAR(200), url TEXT, accessed_at DATE);
CREATE TABLE user_consents (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), user_id UUID NOT NULL REFERENCES users(id), consent_type VARCHAR(100), granted BOOLEAN NOT NULL, created_at TIMESTAMPTZ DEFAULT now());
