--tasks day 4
--task 4_1
select
	dd.year
	, dd.quarter
	, round(sum(fs.net_amount_eur), 2) as revenue_eur
from dwh.fact_sales as fs
join dwh.dim_date as dd 
	on fs.order_date_key = dd.date_key
where fs.is_revenue = true
group by 
	dd.year
	, dd.quarter
order by
	dd.year 
	, dd.quarter
;
	
--task 4_2
select
	dd.day_of_week
	, dd.day_name
	, count(distinct fs.order_id) as orders
from fact_sales as fs
join dim_date as dd 
	on fs.order_date_key = dd.date_key 
group by 
	dd.day_of_week
	, dd.day_name 
order by dd.day_of_week asc
;

--task 4_3


