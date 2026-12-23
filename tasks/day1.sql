select * from dwh.dim_part;


--task1
select * from dwh.dim_warehouse as dw
order by dw.warehouse_code ASC;

-- task2
select 
	(select count(*) from dwh.fact_sales) as sales_lines,
	(select count(*) from dwh.dim_part) as parts,
	(select count(*) from dwh.dim_customer) as customers;

--task3 
select 
	part_id, 
	sku, 
	part_name, 
	round(list_price, 2), 
	list_currency_code
from dwh.dim_part as dp
order by list_price desc, part_id asc
limit 5;

--task4
select distinct dp.category_group 
from dwh.dim_part AS dp
order by dp.category_group asc;

select dp.category_group 
from dwh.dim_part as dp
group by dp.category_group 
order by dp.category_group ASC;

--task 5
select
	dc.customer_id, 
	dc.customer_name, 
	dc.city
from dwh.dim_customer as dc
where 
	dc.country_code = 'PL'
	and 
	dc.customer_type = 'fleet'
order by
	dc.customer_name asc, 
	dc.customer_id asc;

--task 6
select 
	dp.part_id, 
	dp.part_name, 
	dp.description, 
	dp.material
from dwh.dim_part as dp 
where 
	dp.description is null 
	or 
	dp.material is null
order by dp.part_id asc;

--task 7
select 
	dp.part_id 
	, dp.part_name
	, dp.list_price 
	, dp.list_currency_code 
from dwh.dim_part as dp 
where 
	dp.part_name ilike '%filter%'
	and
	dp.list_price between 10 and 30
order by 
	dp.list_price asc, 
	dp.part_id asc
;

--task 8
select 
	line_number
	, part_id
	, quantity
	, unit_price
	, discount_pct
	, net_amount
	, currency_code
from dwh.fact_sales
where order_number = 'SO-2025-000100'
order by line_number asc;

--task 9
select
	order_number
	, line_number
	, ordered_at
	, net_amount
	, currency_code
from dwh.fact_sales as t
where
	order_status = 'returned'
order by 
	ordered_at desc
	, line_number asc
limit 10
;

--task 10
select
	vendor
	, model
	, year_of_production
	, fuel_type
	, power_hp
from dwh.dim_vehicle as dv
where 
	fuel_type in ('electric', 'hybrid')
	and 
	power_hp > 150
order by 
	power_hp desc
	, vendor asc
	, model asc
	, year_of_production asc
;


