-- Drop existing tables for resets
DROP TABLE IF EXISTS Navaid CASCADE;
DROP TABLE IF EXISTS Frequency CASCADE;
DROP TABLE IF EXISTS Runway CASCADE;
DROP TABLE IF EXISTS Airport CASCADE;
DROP TABLE IF EXISTS Region CASCADE;
DROP TABLE IF EXISTS Country CASCADE;

-- Country Table
CREATE TABLE Country (
    id INT PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    continent VARCHAR(10),
    keywords TEXT
);

-- Region Table
CREATE TABLE Region (
    id INT PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    local_code VARCHAR(20),
    name VARCHAR(255) NOT NULL,
    continent VARCHAR(10),
    iso_country VARCHAR(10) REFERENCES Country(code),
    keywords TEXT
);

-- Airport Table
CREATE TABLE Airport (
    id INT PRIMARY KEY,
    ident VARCHAR(20) UNIQUE NOT NULL,
    type VARCHAR(50),
    name VARCHAR(255) NOT NULL,
    latitude_deg NUMERIC(9,6),
    longitude_deg NUMERIC(9,6),
    elevation_ft INT,
    continent VARCHAR(10),
    iso_country VARCHAR(10) REFERENCES Country(code),
    iso_region VARCHAR(20) REFERENCES Region(code),
    municipality VARCHAR(255),
    scheduled_service VARCHAR(10),
    gps_code VARCHAR(20),
    icao_code VARCHAR(20),
    iata_code VARCHAR(20),
    local_code VARCHAR(20)
);

-- Runway Table
CREATE TABLE Runway (
    id INT PRIMARY KEY,
    airport_ref INT REFERENCES Airport(id),
    airport_ident VARCHAR(20) REFERENCES Airport(ident),
    length_ft INT,
    width_ft INT,
    surface VARCHAR(100),
    lighted SMALLINT,
    closed SMALLINT
);

-- FREQUENCY Table
CREATE TABLE Frequency (
    id INT PRIMARY KEY,
    airport_ident VARCHAR(20) REFERENCES Airport(ident),
    type VARCHAR(50),
    description VARCHAR(255),
    frequency_mhz NUMERIC(7,3)
);

-- NAVAID Table
CREATE TABLE Navaid (
    id INT PRIMARY KEY,
    ident VARCHAR(20),
    name VARCHAR(255),
    type VARCHAR(50),
    frequency_khz INT,
    latitude_deg NUMERIC(9,6),
    longitude_deg NUMERIC(9,6),
    elevation_ft INT,
    iso_country VARCHAR(10) REFERENCES Country(code),
    usage VARCHAR(20),
    power VARCHAR(20),
    associated_airport VARCHAR(20) REFERENCES Airport(ident)
);