-- Country
\copy Country(id, code, name, continent, keywords) FROM 'datasets/countries.csv' WITH (FORMAT csv, HEADER true);

-- Region
\copy Region(id, code, local_code, name, continent, iso_country, keywords) FROM 'datasets/regions.csv' WITH (FORMAT csv, HEADER true);

-- Airport
\copy Airport(id, ident, type, name, latitude_deg, longitude_deg, elevation_ft, continent, iso_country, iso_region, municipality, scheduled_service, icao_code, iata_code, gps_code, local_code) FROM 'datasets/airports.csv' WITH (FORMAT csv, HEADER true);

-- Runway
\copy Runway(id, airport_ident, length_ft, width_ft, surface, lighted, closed) FROM 'datasets/runways.csv' WITH (FORMAT csv, HEADER true);

-- Frequency
\copy Frequency(id, airport_ident, type, description, frequency_mhz) FROM 'datasets/airport-frequencies.csv' WITH (FORMAT csv, HEADER true);

-- Navaid
\copy Navaid(id, ident, name, type, frequency_khz, latitude_deg, longitude_deg, elevation_ft, iso_country, usage, power, associated_airport) FROM 'datasets/navaids.csv' WITH (FORMAT csv, HEADER true);