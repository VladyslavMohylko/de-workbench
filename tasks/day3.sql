--tasks day 3
--task 3_1
select 
	category_group
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue), 2) as revenue_eur
from dwh.dim_part as dp 
join fact_sales as fs
on dp.part_id = fs.part_id
group by category_group 
order by 
	revenue_eur desc
	, category_group asc
;

--task 3_2
select
	dc.country_name
	, round(sum(fs.net_amount_eur), 2) as revenue_eur
from dwh.dim_customer as dc 
join dwh.fact_sales as fs
on dc.customer_id = fs.customer_id
where fs.is_revenue = true
group by dc.country_name
order by revenue_eur desc
;

--task 3_3
select
	dp.part_id
	, dp.sku
	, dp.part_name
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue = true), 2) as revenue_eur
from dwh.dim_part as dp 
join dwh.fact_sales as fs 
on dp.part_id = fs.part_id
group by dp.part_id, dp.sku, dp.part_name
order by revenue_eur desc, dp.part_name asc
limit 10
;

--task 3_4
select
	dw.country_code
	, dc.country_code
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue = true), 2) as revenue_eur
from dwh.fact_sales as fs 
join dwh.dim_customer as dc 
	on fs.customer_id = dc.customer_id
join dwh.dim_warehouse as dw
	on fs.warehouse_code = dw.warehouse_code
group by 
	dw.country_code
	, dc.country_code
order by revenue_eur desc, dw.country_code asc, dc.country_code asc
;

--task 3_5
select
	dc.customer_id
	, dc.customer_name
	, dc.customer_type
from dwh.dim_customer as dc
left join dwh.fact_sales as fs
	on dc.customer_id = fs.customer_id 
	and fs.channel = 'online'
where fs.customer_id is null
order by dc.customer_id 
;

--task 3_6






