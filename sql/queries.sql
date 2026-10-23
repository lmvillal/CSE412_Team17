-- Testing Airport and Country relationship queries:

-- return top 10 highest elevation airports in 'United States'
select a.name, a.elevation_ft
from airport a
join country c on a.iso_country = c.code
where c.name = 'United States'
and a.elevation_ft is not null
and a.elevation_ft > 0
order by a.elevation_ft desc
limit 10;


-- get the top 5 countries with the most airports
select c.name as "country_name",
count(a.id) as "total_airports"
from country c
join airport a on c.code = a.iso_country
group by c.name
order by count(a.id) desc
limit 5;

-- ...