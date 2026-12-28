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
select 
	manufacturer_name
	, manufacturer_country_code
	, round(sum(fs.net_amount_eur), 2) as revenue_eur
from dwh.dim_part as dp 
join dwh.fact_sales as fs  
	on dp.part_id = fs.part_id
where fs.is_revenue = true
group by 
	dp.manufacturer_name
	, dp.manufacturer_country_code 
order by revenue_eur desc
;

--task 3_7 
select 
	dv.vendor
	, dv.model
	, count(*) as parts
from dwh.dim_vehicle as dv 
join dwh.bridge_part_vehicle as bpv
	on dv.vehicle_id = bpv.vehicle_id
group by 
	dv.vendor
	, dv.model
order by 
	parts desc
	, dv.vendor
	, dv.model 
limit 10
;

--tast 3_8
with vendor_parts_relation as (
select
	dv.vendor 
	, bpv.part_id
	, count(part_id)
from dwh.dim_vehicle as dv
join dwh.bridge_part_vehicle as bpv
	on dv.vehicle_id = bpv.vehicle_id
group by 
	dv.vendor
	, bpv.part_id
having count(part_id) > 0	
order by dv.vendor
)
select
	vpr.vendor 
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue = true), 2) as revenue_eur
from vendor_parts_relation as vpr
join dwh.fact_sales as fs
	on vpr.part_id = fs.part_id
group by vpr.vendor
order by 
	revenue_eur desc
	, vpr.vendor asc
limit 10
;

--task 3_9
select
	dc.country_code as customer_country
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue = true and dc.country_code = dw.country_code), 2) as domestic_eur
	, round(sum(fs.net_amount_eur) filter(where fs.is_revenue = true and dc.country_code != dw.country_code), 2) as cross_border_eur
	, round((sum(fs.net_amount_eur) filter(where fs.is_revenue = true and dc.country_code != dw.country_code) / 
	sum(fs.net_amount_eur) filter(where fs.is_revenue = true)) * 100, 2) as cross_border_pct
	--, domestic_eur
	--, cross_border_eur
	--, cross_border_pct
from dim_customer as dc 
join fact_sales as fs
	on dc.customer_id = fs.customer_id 
join dim_warehouse as dw
	on fs.warehouse_code = dw.warehouse_code
group by dc.country_code 
order by 1
;

--task 3_10

with comp_parts as (
select
	bpv.part_id
	, bpv.vehicle_id
	, bpv2.part_id as comp_part_id
from bridge_part_vehicle as bpv
join bridge_part_vehicle as bpv2
	on bpv.vehicle_id = bpv2.vehicle_id and bpv.part_id != bpv2.part_id
)
select 
	cp.part_id
	, dp.part_name
	, count(distinct dp2.part_id) filter(where dp.category_code = dp2.category_code) as competing_parts
from comp_parts as cp
join dim_part as dp
	on cp.part_id = dp.part_id
join dim_part as dp2 
	on cp.comp_part_id = dp2.part_id
group by
	cp.part_id
	, dp.part_name
order by 
	competing_parts desc
	, cp.part_id asc
limit 10
;
	













