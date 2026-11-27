----------------------------------------------------------------------
-- SAFE ROUTE AI – COMPLETE DATABASE SCHEMA (WITH ALL 13 TABLES)
-- Includes: Historical Accidents, Reports, Feedback + 10 New Features
----------------------------------------------------------------------


--------------------------------------------------------
-- 1) EXISTING TABLES
--------------------------------------------------------

-- Historical accidents (ML training + real road data)
CREATE TABLE IF NOT EXISTS historical_accidents (
    accident_id SERIAL PRIMARY KEY,
    source TEXT,
    severity INTEGER,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    start_lat DOUBLE PRECISION,
    start_lng DOUBLE PRECISION,
    end_lat DOUBLE PRECISION,
    end_lng DOUBLE PRECISION
);

-- User accident reporting
CREATE TABLE IF NOT EXISTS accident_reports (
    report_id SERIAL PRIMARY KEY,
    address TEXT,
    reported_time TIMESTAMP DEFAULT now(),
    severity INTEGER,
    lat DOUBLE PRECISION,
    lng DOUBLE PRECISION,
    image_path TEXT
);

-- User route feedback
CREATE TABLE IF NOT EXISTS route_feedback (
    feedback_id SERIAL PRIMARY KEY,
    route_id TEXT,
    user_rating INTEGER,
    comment TEXT,
    created_at TIMESTAMP DEFAULT now()
);



--------------------------------------------------------
-- 2) NEW PHASE 1 TABLES – ADVANCED FEATURES
--------------------------------------------------------

--------------------------------------------------------
-- (A) Driver Behavior & Fatigue
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS driver_profile (
    driver_id SERIAL PRIMARY KEY,
    user_id INTEGER,
    experience_years INTEGER,
    age INTEGER,
    fatigue_level INTEGER,   -- 0–10 scale
    risk_score FLOAT,
    last_updated TIMESTAMP DEFAULT NOW()
);


--------------------------------------------------------
-- (B) Event-Based Risk (festivals, protests, marathons)
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS events_risk_data (
    event_id SERIAL PRIMARY KEY,
    event_name VARCHAR(255),
    event_type VARCHAR(100),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    expected_crowd INTEGER,
    risk_boost FLOAT
);


--------------------------------------------------------
-- (C) Real-Time Weather Hazards
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS weather_risk_data (
    weather_id SERIAL PRIMARY KEY,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    condition VARCHAR(50),
    severity INTEGER,             -- 1–5 scale
    wind_speed FLOAT,
    visibility FLOAT,
    rain_intensity FLOAT,
    timestamp TIMESTAMP DEFAULT NOW()
);


--------------------------------------------------------
-- (D) Road Quality & Maintenance
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS road_quality_index (
    road_id SERIAL PRIMARY KEY,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    pothole_density INTEGER,      -- 0–100
    roughness_score FLOAT,
    lane_width FLOAT,
    maintenance_status VARCHAR(50),
    risk_score FLOAT
);


--------------------------------------------------------
-- (E) Emergency Medical Response
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS emergency_response_data (
    response_id SERIAL PRIMARY KEY,
    area_name VARCHAR(255),
    average_response_time INTEGER,  -- minutes
    nearest_hospital VARCHAR(255),
    ambulance_density INTEGER,
    risk_factor FLOAT
);


--------------------------------------------------------
-- (F) Safe Parking Zones
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS parking_safety_score (
    parking_id SERIAL PRIMARY KEY,
    location_name VARCHAR(255),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    lighting_condition INTEGER,   -- 1–5
    crime_rate FLOAT,
    crowd_density INTEGER,
    safety_score FLOAT
);


--------------------------------------------------------
-- (G) Driver Fatigue Breakpoints
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS fatigue_breakpoint (
    breakpoint_id SERIAL PRIMARY KEY,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    rest_area_name VARCHAR(255),
    available_services VARCHAR(255),
    recommended_stop INTEGER      -- after how many KM the user should stop
);


--------------------------------------------------------
-- (H) 24-Hour Accident Hotspot Predictions (ML-generated)
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS hotspot_predictions (
    hotspot_id SERIAL PRIMARY KEY,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    predicted_risk FLOAT,
    timestamp TIMESTAMP DEFAULT NOW()
);


--------------------------------------------------------
-- (I) Vision / Accessibility Modes
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS accessibility_modes (
    user_id INTEGER PRIMARY KEY,
    mode VARCHAR(50),           -- 'normal', 'night_mode', 'colorblind', 'high_contrast'
    font_size INTEGER,
    enable_voice BOOLEAN DEFAULT FALSE
);


--------------------------------------------------------
-- (J) Vehicle Telematics (OBD-II sensors)
--------------------------------------------------------
CREATE TABLE IF NOT EXISTS telemetry_logs (
    log_id SERIAL PRIMARY KEY,
    vehicle_id VARCHAR(100),
    timestamp TIMESTAMP DEFAULT NOW(),
    speed FLOAT,
    brake_pressure FLOAT,
    engine_rpm FLOAT,
    steering_angle FLOAT,
    acceleration FLOAT,
    gps_lat DOUBLE PRECISION,
    gps_lng DOUBLE PRECISION
);



--------------------------------------------------------
-- 3) PERFORMANCE INDEXES FOR FAST ML PIPELINES
--------------------------------------------------------

-- Weather location lookup
CREATE INDEX IF NOT EXISTS idx_weather_location
ON weather_risk_data(latitude, longitude);

-- Road quality lookup
CREATE INDEX IF NOT EXISTS idx_road_quality
ON road_quality_index(latitude, longitude);

-- Hotspot lookup
CREATE INDEX IF NOT EXISTS idx_hotspot_predictions
ON hotspot_predictions(latitude, longitude);

-- Event lookup
CREATE INDEX IF NOT EXISTS idx_events_risk
ON events_risk_data(event_type);

-- Historical accident geo lookup
CREATE INDEX IF NOT EXISTS idx_hist_accidents_geo
ON historical_accidents(start_lat, start_lng);

----------------------------------------------------------------------
-- END OF SCHEMA
----------------------------------------------------------------------
