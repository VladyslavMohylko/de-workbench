--tasks day 5
--task 5_1
select
	case when dc.customer_type in ('workshop', 'fleet') then 'B2B'
	else 'B2C'
	end as segment
	, count(*) as customers
from dwh.dim_customer as dc
group by 1
order by segment asc
;

--task 5_2
select 
	dp.category_group
	, round(sum(fs.net_amount_eur) filter(where extract(year from fs.ordered_at) = 2024), 2) as revenue_2024
	, round(sum(fs.net_amount_eur) filter(where extract(year from fs.ordered_at) = 2025), 2) as revenue_2025
from dwh.dim_part dp 
join dwh.fact_sales as fs
	on dp.part_id = fs.part_id
where fs.is_revenue = true
group by dp.category_group 
order by dp.category_group asc
;