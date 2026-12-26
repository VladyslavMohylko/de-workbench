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

--task 2_5
select
	currency_code
	, count(distinct order_id) as orders
	, sum(net_amount) as revenue_local
	, sum(net_amount_eur) as revenue_eur
from dwh.fact_sales as fs
where fs.is_revenue = 'true'
group by currency_code
order by revenue_eur desc 
;

--task 2_6
select
	channel
	, count(*) as lines
	, round(avg(net_amount_eur), 2) as avg_line_eur
	, round(avg(quantity), 2) avg_quantity
from dwh.fact_sales as fs
where is_revenue = true
group by channel
order by channel asc
;

--task 2_7
select
	list_currency_code
	, condition
	, count(*) as parts
	, round(avg(list_price), 2) avg_list_price
from dwh.dim_part as dm
group by 
	dm.list_currency_code
	, dm.condition
order by 
	list_currency_code asc
	, condition asc
;

-- task 2_8
select 
	customer_id
	, count(distinct order_id) as orders
from dwh.fact_sales as fs 
group by customer_id
having count(distinct order_id) > 150
order by orders desc
;

--task 2_9
select
	extract(year from  ordered_at) as year
	, count(distinct order_id) as orders_total
	, count(distinct order_id) filter(where order_status = 'cancelled') as orders_cancelled
	, count(distinct order_id) filter(where order_status = 'returned') as orders_returned
	, round((cast(count(distinct order_id) filter(where order_status = 'returned') as decimal) / count(distinct order_id)) * 100, 2) as return_rate_pct
from dwh.fact_sales as fs
group by year
order by year 
;

--task 2_10
select 
	discount_pct
	, count(*) filter(where is_revenue = true) as lines
	, round(sum(net_amount_eur) filter(where is_revenue = true), 2) as revenue_eur
	, round(sum(((quantity * unit_price * discount_pct) / 100.0) * exchange_rate_to_eur) filter(where is_revenue = true), 2)  as discount_eur
from dwh.fact_sales as fs
group by discount_pct 
order by discount_pct 
;












	







