-- SELECT queries:
-- From proposal: list all large airports whose elevation is higher than 5,280 feet above sea level
select a.name, a.elevation_ft
from airport a
where a.type = 'large_airport'
and a.elevation_ft is not null
and a.elevation_ft > 5280;

-- List the top 5 countries with the most airports
select c.name as "country_name",
count(a.id) as "total_airports"
from country c
join airport a on c.code = a.iso_country
group by c.name
order by count(a.id) desc
limit 5;

-- Zach's SELECT query
select distinct
    a.ident,
    a.name as airport,
    r.name as region,
    rw.length_ft
from airport a
join region r on r.code = a.iso_region
join runway rw on rw.airport_ident = a.ident
where a.name ilike '%Air Force Base%'
  and (r.name ilike 'California' or a.iso_region = 'US-CA')
  and rw.length_ft > 10000
order by rw.length_ft desc, a.ident asc;

-- end of SELECT queries

-- INSERT query:
-- Insert new custom CSE412 team 17 airfield in the 'United States'
delete from airport where id = 999412 or ident = 'CSE412'; -- ignore this, it's just to clean insertion from previous tests

insert into airport (
    id, ident, type, name, latitude_deg, longitude_deg, 
    elevation_ft, continent, iso_country, iso_region, municipality
) values (
    999412, 'CSE412', 'small_airport', 'Team Seventeen Airfield', 
    33.3062, -111.8413, 1234, 'NA', 'US', 'US-AZ', 'Chandler'
);

-- Verify the insertion
select id, ident, name, type, elevation_ft, iso_country, iso_region
from airport 
where ident = 'CSE412';

-- end of INSERT queries

-- UPDATE query:
-- Updating our inserted custom airfield type and elevation
update airport
set type = 'large_airport',
elevation_ft = 67
where ident = 'CSE412';

-- Verify the update
select id, ident, name, type, elevation_ft, iso_country, iso_region
from airport
where ident = 'CSE412';

-- end of UPDATE queries

-- DELETE query:
-- Deleting the custom airfield we inserted and updated
delete from airport
where ident = 'CSE412';

-- Verify the deletion 
select id, ident, name, type, elevation_ft, iso_country, iso_region 
from airport 
where ident = 'CSE412';

-- end of DELETE queries