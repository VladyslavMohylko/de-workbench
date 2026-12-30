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
select
	min(fs.ordered_at) as first_order_at
	, max(fs.ordered_at) as last_order_at
	, count(distinct to_char(fs.ordered_at, 'yyyy-mm-dd')) as order_days
from dwh.fact_sales as fs
;

--task 4_4
select
	to_char(fs.ordered_at, 'yyyy-mm') as year_month
	, round(sum(fs.net_amount_eur), 2) as revenue_eur
from dwh.fact_sales as fs
where extract(year from fs.ordered_at) = 2025 and fs.is_revenue = true
group by to_char(fs.ordered_at, 'yyyy-mm')
order by year_month asc
;

--task 4_5
select 
	extract(hour from fs.ordered_at) as hour
	, count(distinct fs.ordered_at) as orders
from fact_sales as fs
where fs.channel = 'online'
group by 1
order by 1
;

--task 4_6
with weekend_orders as (
select
	dd.year
	--, case when dd.day_of_week in (6, 7) then 'weekend'
	--else 'common_day'
	--end as day_cathegory
	, count(distinct fs.order_id) as weekend_orders 
from dwh.fact_sales as fs
join dwh.dim_date as dd
	on fs.order_date_key = dd.date_key
where dd.day_of_week in (6, 7)
group by 
	year
	--, day_cathegory 
)
, all_orders as (
select 
	dd.year
	, count(distinct fs.order_id) as all_orders
from dwh.fact_sales as fs
join dwh.dim_date as dd
	on fs.order_date_key = dd.date_key
group by year
)
select
	wo.year 
	, wo.weekend_orders 
	, ao.all_orders 
	, round((100 * wo.weekend_orders::decimal / ao.all_orders), 2) as weekend_pct
from weekend_orders as wo
join all_orders as ao
	on wo.year = ao.year
;

--task 4_7
select 
	dd.full_date
	, dd.day_name
from dwh.dim_date as dd
left join dwh.fact_sales as fs
	on fs.order_date_key = dd.date_key
where 
	dd.year in (2024, 2025) 
	and fs.order_date_key is null
order by dd.full_date
;

--task 4_8
select 
	count(*) as customers
	, round(avg(dc.first_order_date - dc.customer_since), 2) as avg_days
	, min(dc.first_order_date - dc.customer_since) as min_days
	, max(dc.first_order_date - dc.customer_since) as max_days
from dwh.dim_customer as dc
where dc.customer_since >= '2024-01-01'
; 

--taks 4_9
select
	dd.full_date
	, dd.day_name 
	, count(distinct fs.order_id) as orders
	, round((sum(fs.net_amount_eur) filter(where fs.is_revenue)), 2) as revenue_eur
from dwh.dim_date as dd
join dwh.fact_sales as fs 
	on dd.date_key = fs.order_date_key
group by 
	dd.full_date
	, dd.day_name
order by 
	orders desc
	, dd.full_date asc 
limit 5
;

--task 4_10
select
	count(distinct fs.order_id) as orders
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue), 2) as revenue_eur
from dwh.fact_sales as fs 
--where to_char(fs.ordered_at, 'yyyy-mm-dd')::date >= (select max(fs2.ordered_at) from dwh.fact_sales as fs2) - interval '90 day' 
where fs.ordered_at > (select max(fs2.ordered_at) from dwh.fact_sales as fs2) - interval '90 day'
;











