-- -- populate Country Table
-- \copy Country(id, code, name, continent, keywords) FROM 'datasets/countries.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- -- populate Region Table
-- \copy Region(id, code, local_code, name, continent, iso_country, keywords) FROM 'datasets/regions.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- -- populate Airport Table
-- \copy Airport(id, ident, type, name, latitude_deg, longitude_deg, elevation_ft, continent, iso_country, iso_region, municipality, scheduled_service, gps_code, icao_code, iata_code, local_code) FROM 'datasets/airports.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- -- populate Runway Table
-- \copy Runway(id, airport_ref, airport_ident, length_ft, width_ft, surface, lighted, closed) FROM 'datasets/runways.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- -- populate Frequency Table
-- \copy Frequency(id, airport_ident, type, description, frequency_mhz) FROM 'datasets/airport-frequencies.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- -- populate Navaid Table
-- \copy Navaid(id, ident, name, type, frequency_khz, latitude_deg, longitude_deg, elevation_ft, iso_country, usage, power, associated_airport) FROM 'datasets/navaids.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');

-- Testing population script using staging tables so we can drop unmapped csv columns
-- populate Country Table
CREATE TEMP TABLE stage_country (
    id INT, code VARCHAR(10), name VARCHAR(255), continent VARCHAR(10), wikipedia_link TEXT, keywords TEXT
);
\copy stage_country FROM 'datasets/countries.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Country (id, code, name, continent, keywords)
SELECT id, code, name, continent, keywords FROM stage_country;
DROP TABLE stage_country;


-- populate Region Table
CREATE TEMP TABLE stage_region (
    id INT, code VARCHAR(20), local_code VARCHAR(20), name VARCHAR(255), continent VARCHAR(10), iso_country VARCHAR(10), wikipedia_link TEXT, keywords TEXT
);
\copy stage_region FROM 'datasets/regions.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Region (id, code, local_code, name, continent, iso_country, keywords)
SELECT id, code, local_code, name, continent, iso_country, keywords FROM stage_region;
DROP TABLE stage_region;


-- populate Airport Table
CREATE TEMP TABLE stage_airport (
    id INT, ident VARCHAR(20), type VARCHAR(50), name VARCHAR(255), latitude_deg NUMERIC(9,6), longitude_deg NUMERIC(9,6), elevation_ft INT, continent VARCHAR(10), iso_country VARCHAR(10), iso_region VARCHAR(20), municipality VARCHAR(255), scheduled_service VARCHAR(10), gps_code VARCHAR(20), icao_code VARCHAR(20), iata_code VARCHAR(20), local_code VARCHAR(20), home_link TEXT, wikipedia_link TEXT, keywords TEXT
);
\copy stage_airport FROM 'datasets/airports.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Airport (id, ident, type, name, latitude_deg, longitude_deg, elevation_ft, continent, iso_country, iso_region, municipality, scheduled_service, gps_code, icao_code, iata_code, local_code)
SELECT id, ident, type, name, latitude_deg, longitude_deg, elevation_ft, continent, iso_country, iso_region, municipality, scheduled_service, gps_code, icao_code, iata_code, local_code FROM stage_airport;
DROP TABLE stage_airport;


-- populate Runway Table
CREATE TEMP TABLE stage_runway (
    id INT, airport_ref INT, airport_ident VARCHAR(20), length_ft INT, width_ft INT, surface VARCHAR(100), lighted SMALLINT, closed SMALLINT, le_ident VARCHAR(20), le_latitude_deg NUMERIC(9,6), le_longitude_deg NUMERIC(9,6), le_elevation_ft INT, le_heading_degT NUMERIC(5,1), le_displaced_threshold_ft INT, he_ident VARCHAR(20), he_latitude_deg NUMERIC(9,6), he_longitude_deg NUMERIC(9,6), he_elevation_ft INT, he_heading_degT NUMERIC(5,1), he_displaced_threshold_ft INT
);
\copy stage_runway FROM 'datasets/runways.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Runway (id, airport_ref, airport_ident, length_ft, width_ft, surface, lighted, closed)
SELECT id, airport_ref, airport_ident, length_ft, width_ft, surface, lighted, closed FROM stage_runway;
DROP TABLE stage_runway;


-- populate Frequency Table
CREATE TEMP TABLE stage_frequency (
    id INT, airport_ref INT, airport_ident VARCHAR(20), type VARCHAR(50), description VARCHAR(255), frequency_mhz NUMERIC(7,3)
);
\copy stage_frequency FROM 'datasets/airport-frequencies.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Frequency (id, airport_ident, type, description, frequency_mhz)
SELECT id, airport_ident, type, description, frequency_mhz FROM stage_frequency;
DROP TABLE stage_frequency;


-- populate Navaid Table
CREATE TEMP TABLE stage_navaid (
    id INT, filename TEXT, ident VARCHAR(20), name VARCHAR(255), type VARCHAR(50), frequency_khz INT, latitude_deg NUMERIC(9,6), longitude_deg NUMERIC(9,6), elevation_ft INT, iso_country VARCHAR(10), dme_frequency_khz INT, dme_channel VARCHAR(20), dme_latitude_deg NUMERIC(9,6), dme_longitude_deg NUMERIC(9,6), dme_elevation_ft INT, slaved_variation_deg NUMERIC(6,3), magnetic_variation_deg NUMERIC(6,3), usage VARCHAR(20), power VARCHAR(20), associated_airport VARCHAR(20)
);
\copy stage_navaid FROM 'datasets/navaids.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',');
INSERT INTO Navaid (id, ident, name, type, frequency_khz, latitude_deg, longitude_deg, elevation_ft, iso_country, usage, power, associated_airport)
SELECT id, ident, name, type, frequency_khz, latitude_deg, longitude_deg, elevation_ft, iso_country, usage, power, associated_airport FROM stage_navaid;
DROP TABLE stage_navaid;