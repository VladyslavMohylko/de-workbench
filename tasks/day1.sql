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



