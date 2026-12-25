--day 2 tasks

--task 2_1
select 
	round(sum(net_amount_eur), 2) as revenue_eur
from dwh.fact_sales as fs
where is_revenue = 'true'
;

--taks 2_2
select
	order_status
	, count(distinct order_id) as orders
	, count(*) as lines 
from dwh.fact_sales as fs 
group by order_status
order by count(distinct order_id) desc
;

--task 2_3
with order_year as (
select 
	*
	, to_char(ordered_at, 'yyyy') as order_year
	--, date_part('year', cast(ordered_at as date))
	--, extract(year from cast(ordered_at as date))
from dwh.fact_sales as fs
where is_revenue = 'true'
)
select 
	order_year as year
	, round(sum(net_amount_eur), 2) as revenue_eur
from order_year
group by order_year
order by order_year asc
;

--task 2_4
select
	customer_type
	, count(*) as customers
from dwh.dim_customer as dc
group by customer_type
order by count(*) desc;




