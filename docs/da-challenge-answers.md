# SQL challenge: expected results

Compare the result of your query with the table of the exercise: the same number of rows (in the
heading), the same order, and exactly the same values, rounded as the exercise says. Times are UTC.
[The exercises](da-challenge.md) · [Reference queries](da-challenge-queries.md)

## Day 1: First look

### 1.1 · 5 rows

| warehouse_code | city | country_code | country_name |
|---|---|---|---|
| BER-01 | Berlin | DE | Germany |
| BHX-01 | Birmingham | GB | United Kingdom |
| CHI-01 | Chicago | US | United States |
| RTM-01 | Rotterdam | NL | Netherlands |
| WAW-01 | Warsaw | PL | Poland |

### 1.2 · 1 row

| sales_lines | parts | customers |
|---|---|---|
| 43293 | 100 | 416 |

### 1.3 · 5 rows

| part_id | sku | part_name | list_price | list_currency_code |
|---|---|---|---|---|
| 97 | ENG-TRB-0097 | Electronic Turbocharger Actuator | 2816.90 | PLN |
| 76 | LGT-HDL-0076 | Halogen Headlight, Right | 2522.50 | PLN |
| 35 | ENG-TRB-0035 | Turbocharger with Gasket Set | 2515.90 | PLN |
| 53 | LGT-HDL-0053 | Halogen Headlight, Left | 1988.95 | PLN |
| 24 | ENG-TRB-0024 | Turbocharger | 1771.50 | PLN |

### 1.4 · 12 rows

| category_group |
|---|
| Body |
| Brakes |
| Climate Control |
| Cooling |
| Drivetrain |
| Electrical |
| Engine |
| Exhaust |
| Filters |
| Lighting |
| Steering |
| Suspension |

### 1.5 · 13 rows

| customer_id | customer_name | city |
|---|---|---|
| 44 | Dąbrowski Transport | Poznań |
| 201 | Gdańsk Taxi Fleet | Gdańsk |
| 184 | Gdańsk Van Rental | Gdańsk |
| 368 | Kamiński Logistics | Gdańsk |
| 408 | Kraków Van Rental | Kraków |
| 364 | Łódź Van Rental | Łódź |
| 25 | Mazur Logistics | Poznań |
| 122 | Poznań Taxi Fleet | Poznań |
| 327 | Warsaw Van Rental | Warsaw |
| 415 | Warsaw Van Rental 2 | Warsaw |
| 318 | Wiśniewski Logistics | Wrocław |
| 269 | Wrocław Van Rental | Wrocław |
| 360 | Wrocław Van Rental 2 | Wrocław |

### 1.6 · 19 rows

| part_id | part_name | description | material |
|---|---|---|---|
| 3 | Diesel Fuel Filter | NULL | aluminium |
| 21 | Clutch Kit, 3-Piece | For manual gearboxes. | NULL |
| 22 | LED Headlight, Left | NULL | polycarbonate |
| 27 | LED Headlight, Right | NULL | polycarbonate |
| 39 | Activated Carbon Cabin Filter | NULL | activated carbon |
| 43 | Starter Motor 2.0 kW | NULL | aluminium |
| 44 | Electric Coolant Pump | Moves coolant through the engine and radiator. | NULL |
| 50 | Spin-On Oil Filter | Replace at every oil change. Sealing ring included. | NULL |
| 53 | Halogen Headlight, Left | NULL | polycarbonate |
| 54 | Diesel Fuel Filter Insert | NULL | cellulose |
| 62 | Start-Stop Battery 80 Ah | NULL | lead-acid AGM |
| 68 | Anti-Allergen Cabin Filter | NULL | synthetic fleece |
| 72 | Low-Dust Ceramic Brake Pad Set | NULL | ceramic |
| 82 | Reinforced Clutch Kit | For manual gearboxes. | NULL |
| 85 | Cabin Filter Twin Pack | NULL | activated carbon |
| 86 | Iridium Spark Plug Set of 4 | NULL | iridium |
| 88 | Auxiliary 12 V Battery | Maintenance-free 12 V battery. | NULL |
| 96 | Control Arm Repair Kit | Includes ball joint and bushings. Wheel alignment needed after fitting. | NULL |
| 100 | Diesel Fuel Filter with Heater | For diesel engines. Bleed the fuel system after fitting. | NULL |

### 1.7 · 6 rows

| part_id | part_name | list_price | list_currency_code |
|---|---|---|---|
| 50 | Spin-On Oil Filter | 11.25 | USD |
| 89 | Engine Air Filter, Dust Protect | 16.90 | EUR |
| 25 | Oil Filter Cartridge | 21.90 | USD |
| 39 | Activated Carbon Cabin Filter | 22.50 | EUR |
| 1 | Engine Air Filter | 26.50 | GBP |
| 4 | Cabin Pollen Filter | 27.99 | GBP |

### 1.8 · 2 rows

| line_number | part_id | quantity | unit_price | discount_pct | net_amount | currency_code |
|---|---|---|---|---|---|---|
| 1 | 1 | 2 | 26.26 | 8.00 | 48.32 | GBP |
| 2 | 28 | 4 | 23.57 | 8.00 | 86.74 | GBP |

### 1.9 · 10 rows

| order_number | line_number | ordered_at | net_amount | currency_code |
|---|---|---|---|---|
| SO-2025-007741 | 1 | 2025-12-30 16:49:37 | 100.63 | PLN |
| SO-2025-007741 | 2 | 2025-12-30 16:49:37 | 788.67 | PLN |
| SO-2025-007741 | 3 | 2025-12-30 16:49:37 | 138.18 | PLN |
| SO-2025-007553 | 1 | 2025-12-17 06:20:42 | 134.48 | GBP |
| SO-2025-007553 | 2 | 2025-12-17 06:20:42 | 372.21 | GBP |
| SO-2025-007553 | 3 | 2025-12-17 06:20:42 | 130.68 | GBP |
| SO-2025-007512 | 1 | 2025-12-15 15:46:07 | 35.59 | EUR |
| SO-2025-007512 | 2 | 2025-12-15 15:46:07 | 15.71 | EUR |
| SO-2025-007512 | 3 | 2025-12-15 15:46:07 | 40.42 | EUR |
| SO-2025-007505 | 1 | 2025-12-15 12:56:31 | 10.75 | USD |

### 1.10 · 6 rows

| vendor | model | year_of_production | fuel_type | power_hp |
|---|---|---|---|---|
| Tesla | Model 3 | 2021 | electric | 283 |
| Tesla | Model Y | 2022 | electric | 283 |
| Toyota | Camry | 2020 | hybrid | 218 |
| Toyota | RAV4 | 2020 | hybrid | 218 |
| Hyundai | Kona Electric | 2020 | electric | 204 |
| Kia | e-Niro | 2020 | electric | 204 |

## Day 2: Counting and adding up

### 2.1 · 1 row

| revenue_eur |
|---|
| 4280889.38 |

### 2.2 · 3 rows

| order_status | orders | lines |
|---|---|---|
| completed | 13944 | 41163 |
| returned | 436 | 1306 |
| cancelled | 283 | 824 |

### 2.3 · 2 rows

| year | revenue_eur |
|---|---|
| 2024 | 1918459.59 |
| 2025 | 2362429.79 |

### 2.4 · 3 rows

| customer_type | customers |
|---|---|
| workshop | 227 |
| retail | 127 |
| fleet | 62 |

### 2.5 · 4 rows

| currency_code | orders | revenue_local | revenue_eur |
|---|---|---|---|
| EUR | 4667 | 1331132.06 | 1331132.06 |
| USD | 3164 | 1287715.51 | 1190070.88 |
| GBP | 3537 | 914570.46 | 1032347.65 |
| PLN | 2576 | 3077697.71 | 727338.79 |

### 2.6 · 3 rows

| channel | lines | avg_line_eur | avg_quantity |
|---|---|---|---|
| counter | 3835 | 81.00 | 1.66 |
| online | 24020 | 112.69 | 2.44 |
| phone | 13308 | 94.93 | 2.03 |

### 2.7 · 8 rows

| list_currency_code | condition | parts | avg_list_price |
|---|---|---|---|
| EUR | new | 33 | 97.18 |
| EUR | remanufactured | 4 | 292.22 |
| GBP | new | 22 | 143.09 |
| GBP | remanufactured | 1 | 345.95 |
| PLN | new | 18 | 575.14 |
| PLN | remanufactured | 3 | 1881.80 |
| PLN | used | 3 | 1703.57 |
| USD | new | 16 | 171.28 |

### 2.8 · 7 rows

| customer_id | orders |
|---|---|
| 36 | 282 |
| 255 | 257 |
| 268 | 234 |
| 398 | 205 |
| 386 | 173 |
| 374 | 167 |
| 68 | 154 |

### 2.9 · 2 rows

| year | orders_total | orders_cancelled | orders_returned | return_rate_pct |
|---|---|---|---|---|
| 2024 | 6916 | 123 | 214 | 3.09 |
| 2025 | 7747 | 160 | 222 | 2.87 |

### 2.10 · 6 rows

| discount_pct | lines | revenue_eur | discount_eur |
|---|---|---|---|
| 0.00 | 4936 | 421323.99 | 0.00 |
| 5.00 | 410 | 34817.56 | 1832.50 |
| 8.00 | 19788 | 1559130.96 | 135576.69 |
| 12.00 | 12288 | 1863698.63 | 254140.75 |
| 13.00 | 1910 | 137497.28 | 20545.58 |
| 17.00 | 1831 | 264420.96 | 54158.47 |

## Day 3: Joins

### 3.1 · 12 rows

| category_group | revenue_eur |
|---|---|
| Engine | 708064.91 |
| Brakes | 596030.05 |
| Electrical | 590506.12 |
| Filters | 483425.60 |
| Suspension | 373406.35 |
| Drivetrain | 358762.19 |
| Cooling | 358301.04 |
| Body | 287496.30 |
| Lighting | 156000.88 |
| Exhaust | 151093.72 |
| Climate Control | 149479.50 |
| Steering | 68322.72 |

### 3.2 · 5 rows

| country_name | revenue_eur |
|---|---|
| United States | 1190070.88 |
| United Kingdom | 1032347.65 |
| Poland | 727338.79 |
| Germany | 692271.92 |
| Netherlands | 638860.14 |

### 3.3 · 10 rows

| part_id | sku | part_name | revenue_eur |
|---|---|---|---|
| 65 | ENG-TRB-0065 | Variable Geometry Turbocharger | 110484.28 |
| 67 | DRV-CLU-0067 | Clutch Release Bearing | 97544.16 |
| 82 | DRV-CLU-0082 | Reinforced Clutch Kit | 92549.31 |
| 97 | ENG-TRB-0097 | Electronic Turbocharger Actuator | 92284.43 |
| 92 | BRK-DSC-0092 | Drilled Performance Brake Disc | 92266.77 |
| 61 | BRK-DSC-0061 | Coated Front Brake Disc | 91030.13 |
| 32 | DRV-CLU-0032 | Clutch Kit with Dual-Mass Flywheel | 88994.22 |
| 63 | IGN-COI-0063 | Ignition Coil with Connector | 85977.72 |
| 17 | AC-CMP-0017 | Air Conditioning Compressor | 84976.42 |
| 15 | COL-RAD-0015 | Engine Cooling Radiator | 82971.64 |

### 3.4 · 25 rows

| warehouse_country | customer_country | revenue_eur |
|---|---|---|
| GB | US | 312348.88 |
| GB | GB | 267119.77 |
| NL | US | 245569.98 |
| PL | US | 240029.85 |
| US | US | 229370.81 |
| NL | GB | 220053.15 |
| PL | GB | 204730.16 |
| US | GB | 194873.01 |
| GB | PL | 186301.50 |
| GB | DE | 178229.75 |
| NL | PL | 166373.89 |
| DE | US | 162751.36 |
| GB | NL | 160943.41 |
| DE | GB | 145571.56 |
| US | PL | 143546.25 |
| US | DE | 143530.52 |
| NL | DE | 143134.79 |
| PL | PL | 136584.47 |
| NL | NL | 134672.59 |
| PL | NL | 134485.43 |
| PL | DE | 133667.88 |
| US | NL | 128325.84 |
| DE | PL | 94532.68 |
| DE | DE | 93708.98 |
| DE | NL | 80432.87 |

### 3.5 · 5 rows

| customer_id | customer_name | customer_type |
|---|---|---|
| 55 | Moore Garage | workshop |
| 78 | Koch Spares | retail |
| 166 | Parts Corner Rotterdam 2 | retail |
| 331 | Schneider Car Parts 3 | retail |
| 391 | Weber Car Parts | retail |

### 3.6 · 10 rows

| manufacturer_name | manufacturer_country_code | revenue_eur |
|---|---|---|
| Rheinwerk Automotive | DE | 814654.26 |
| Hansol Mobility | KR | 651222.45 |
| Kaminari Electric | JP | 629647.12 |
| Ironbridge Parts Co. | US | 596336.68 |
| Polmotor | PL | 424769.19 |
| Lumiere Optique | FR | 268963.56 |
| Bosphorus Components | TR | 261001.57 |
| Nordfilter | SE | 254272.52 |
| Iberia Clima | ES | 198198.49 |
| Freno Veloce | IT | 181823.54 |

### 3.7 · 10 rows

| vendor | model | parts |
|---|---|---|
| BMW | 3 Series | 12 |
| Volkswagen | Golf | 10 |
| Fiat | 500 | 9 |
| Volkswagen | Tiguan | 8 |
| Volvo | XC60 | 8 |
| BMW | 5 Series | 7 |
| Skoda | Kodiaq | 7 |
| Ford | Focus | 6 |
| Honda | Civic | 6 |
| Hyundai | Kona Electric | 6 |

### 3.8 · 10 rows

| vendor | revenue_eur |
|---|---|
| Volkswagen | 906858.55 |
| Hyundai | 600501.90 |
| Kia | 550448.42 |
| Ford | 549947.43 |
| Skoda | 470366.16 |
| BMW | 441152.72 |
| Fiat | 438631.27 |
| Audi | 403516.09 |
| SEAT | 369703.69 |
| Honda | 317277.30 |

*The vendors add up to far more than the total revenue: one part fits cars of several brands, so its revenue is counted once for each brand. With a many-to-many bridge, totals across the bridge are never additive.*

### 3.9 · 5 rows

| customer_country | domestic_eur | cross_border_eur | cross_border_pct |
|---|---|---|---|
| DE | 93708.98 | 598562.94 | 86.46 |
| GB | 267119.77 | 765227.88 | 74.13 |
| NL | 134672.59 | 504187.55 | 78.92 |
| PL | 136584.47 | 590754.32 | 81.22 |
| US | 229370.81 | 960700.07 | 80.73 |

### 3.10 · 10 rows

| part_id | part_name | competing_parts |
|---|---|---|
| 28 | Platinum Spark Plug | 2 |
| 56 | Nickel Spark Plug | 2 |
| 86 | Iridium Spark Plug Set of 4 | 2 |
| 4 | Cabin Pollen Filter | 1 |
| 5 | Heated Door Mirror, Left | 1 |
| 14 | AGM Starter Battery 70 Ah | 1 |
| 16 | Alternator 140 A | 1 |
| 18 | Front Shock Absorber | 1 |
| 21 | Clutch Kit, 3-Piece | 1 |
| 23 | Starter Motor 1.4 kW | 1 |

## Day 4: Dates and time

### 4.1 · 8 rows

| year | quarter | revenue_eur |
|---|---|---|
| 2024 | 1 | 484281.26 |
| 2024 | 2 | 481944.95 |
| 2024 | 3 | 467246.96 |
| 2024 | 4 | 484986.42 |
| 2025 | 1 | 568649.61 |
| 2025 | 2 | 597875.40 |
| 2025 | 3 | 571166.14 |
| 2025 | 4 | 624738.64 |

### 4.2 · 7 rows

| day_of_week | day_name | orders |
|---|---|---|
| 1 | Monday | 2904 |
| 2 | Tuesday | 2848 |
| 3 | Wednesday | 2569 |
| 4 | Thursday | 2536 |
| 5 | Friday | 2425 |
| 6 | Saturday | 1131 |
| 7 | Sunday | 250 |

### 4.3 · 1 row

| first_order_at | last_order_at | order_days |
|---|---|---|
| 2024-01-01 07:06:20 | 2025-12-31 15:25:03 | 719 |

### 4.4 · 12 rows

| year_month | revenue_eur |
|---|---|
| 2025-01 | 198691.70 |
| 2025-02 | 162975.99 |
| 2025-03 | 206981.92 |
| 2025-04 | 192796.34 |
| 2025-05 | 207456.98 |
| 2025-06 | 197622.08 |
| 2025-07 | 203198.82 |
| 2025-08 | 164438.29 |
| 2025-09 | 203529.03 |
| 2025-10 | 229356.60 |
| 2025-11 | 220468.05 |
| 2025-12 | 174913.99 |

### 4.5 · 24 rows

| hour | orders |
|---|---|
| 0 | 62 |
| 1 | 79 |
| 2 | 52 |
| 3 | 62 |
| 4 | 49 |
| 5 | 132 |
| 6 | 257 |
| 7 | 347 |
| 8 | 502 |
| 9 | 608 |
| 10 | 576 |
| 11 | 459 |
| 12 | 479 |
| 13 | 449 |
| 14 | 505 |
| 15 | 510 |
| 16 | 439 |
| 17 | 422 |
| 18 | 427 |
| 19 | 499 |
| 20 | 466 |
| 21 | 361 |
| 22 | 260 |
| 23 | 125 |

### 4.6 · 2 rows

| year | weekend_orders | all_orders | weekend_pct |
|---|---|---|---|
| 2024 | 635 | 6916 | 9.18 |
| 2025 | 746 | 7747 | 9.63 |

### 4.7 · 12 rows

| full_date | day_name |
|---|---|
| 2024-01-28 | Sunday |
| 2024-02-11 | Sunday |
| 2024-03-17 | Sunday |
| 2024-05-05 | Sunday |
| 2024-07-28 | Sunday |
| 2024-08-04 | Sunday |
| 2024-09-01 | Sunday |
| 2024-10-27 | Sunday |
| 2024-12-25 | Wednesday |
| 2025-02-23 | Sunday |
| 2025-06-01 | Sunday |
| 2025-12-21 | Sunday |

### 4.8 · 1 row

| customers | avg_days | min_days | max_days |
|---|---|---|---|
| 127 | 28.47 | 0 | 250 |

### 4.9 · 5 rows

| full_date | day_name | orders | revenue_eur |
|---|---|---|---|
| 2025-03-17 | Monday | 51 | 14048.98 |
| 2025-10-13 | Monday | 47 | 16239.76 |
| 2025-03-24 | Monday | 45 | 14572.22 |
| 2025-10-06 | Monday | 44 | 14140.05 |
| 2025-05-27 | Tuesday | 43 | 11722.68 |

### 4.10 · 1 row

| orders | revenue_eur |
|---|---|
| 2019 | 612202.54 |

## Day 5: CASE, buckets and pivots

### 5.1 · 2 rows

| segment | customers |
|---|---|
| B2B | 289 |
| B2C | 127 |

### 5.2 · 12 rows

| category_group | revenue_2024 | revenue_2025 |
|---|---|---|
| Body | 128476.01 | 159020.29 |
| Brakes | 265700.13 | 330329.92 |
| Climate Control | 75587.91 | 73891.59 |
| Cooling | 170870.37 | 187430.67 |
| Drivetrain | 212168.99 | 146593.20 |
| Electrical | 270628.85 | 319877.27 |
| Engine | 291886.61 | 416178.30 |
| Exhaust | 45913.74 | 105179.98 |
| Filters | 204416.04 | 279009.56 |
| Lighting | 73729.70 | 82271.18 |
| Steering | 29912.55 | 38410.17 |
| Suspension | 149168.69 | 224237.66 |

### 5.3 · 3 rows

| channel | orders_2024 | orders_2025 |
|---|---|---|
| counter | 927 | 1016 |
| online | 3618 | 4509 |
| phone | 2371 | 2222 |

### 5.4 · 4 rows

| bucket | orders | share_pct |
|---|---|---|
| < 100 | 3272 | 23.47 |
| 100-499 | 8179 | 58.66 |
| 500-999 | 1973 | 14.15 |
| 1000+ | 520 | 3.73 |

### 5.5 · 12 rows

| year_month | gb | de | pl | nl | us |
|---|---|---|---|---|---|
| 2025-01 | 48477.83 | 26643.89 | 40432.18 | 27278.02 | 55859.78 |
| 2025-02 | 38439.28 | 31562.41 | 31523.74 | 21848.39 | 39602.17 |
| 2025-03 | 63334.21 | 32225.85 | 35697.38 | 24821.01 | 50903.47 |
| 2025-04 | 47971.24 | 24879.60 | 31310.08 | 22690.84 | 65944.58 |
| 2025-05 | 58656.47 | 35858.76 | 29786.23 | 32543.71 | 50611.81 |
| 2025-06 | 45705.53 | 32920.35 | 34361.35 | 27512.08 | 57122.77 |
| 2025-07 | 50340.98 | 37658.35 | 34253.27 | 30589.19 | 50357.03 |
| 2025-08 | 38837.58 | 23910.26 | 32447.46 | 27431.52 | 41811.47 |
| 2025-09 | 37548.92 | 36725.63 | 32953.11 | 34838.92 | 61462.45 |
| 2025-10 | 45929.16 | 41007.52 | 46461.15 | 32317.20 | 63641.57 |
| 2025-11 | 42863.67 | 37935.89 | 36013.81 | 32432.28 | 71222.40 |
| 2025-12 | 35822.50 | 23672.97 | 34224.96 | 27159.38 | 54034.18 |

### 5.6 · 12 rows

| category_group | revenue_2024 | revenue_2025 | growth_pct |
|---|---|---|---|
| Exhaust | 45913.74 | 105179.98 | 129.08 |
| Suspension | 149168.69 | 224237.66 | 50.32 |
| Engine | 291886.61 | 416178.30 | 42.58 |
| Filters | 204416.04 | 279009.56 | 36.49 |
| Steering | 29912.55 | 38410.17 | 28.41 |
| Brakes | 265700.13 | 330329.92 | 24.32 |
| Body | 128476.01 | 159020.29 | 23.77 |
| Electrical | 270628.85 | 319877.27 | 18.20 |
| Lighting | 73729.70 | 82271.18 | 11.58 |
| Cooling | 170870.37 | 187430.67 | 9.69 |
| Climate Control | 75587.91 | 73891.59 | -2.24 |
| Drivetrain | 212168.99 | 146593.20 | -30.91 |

### 5.7 · 12 rows

| category_group | lines | returned_lines | return_rate_pct |
|---|---|---|---|
| Electrical | 2787 | 157 | 5.63 |
| Suspension | 2460 | 86 | 3.50 |
| Climate Control | 295 | 10 | 3.39 |
| Exhaust | 737 | 23 | 3.12 |
| Filters | 10545 | 319 | 3.03 |
| Engine | 4947 | 146 | 2.95 |
| Cooling | 3441 | 100 | 2.91 |
| Lighting | 447 | 13 | 2.91 |
| Steering | 5470 | 151 | 2.76 |
| Brakes | 4064 | 105 | 2.58 |
| Body | 7263 | 178 | 2.45 |
| Drivetrain | 837 | 18 | 2.15 |

### 5.8 · 12 rows

| month | ele_bat | bdy_wip | ac_cmp | flt_cab |
|---|---|---|---|---|
| 1 | 253 | 1288 | 29 | 700 |
| 2 | 198 | 829 | 23 | 635 |
| 3 | 158 | 873 | 15 | 669 |
| 4 | 112 | 987 | 29 | 941 |
| 5 | 131 | 1102 | 27 | 872 |
| 6 | 115 | 705 | 46 | 466 |
| 7 | 124 | 1102 | 52 | 674 |
| 8 | 91 | 758 | 43 | 411 |
| 9 | 121 | 1066 | 36 | 597 |
| 10 | 123 | 1861 | 17 | 817 |
| 11 | 131 | 1676 | 39 | 727 |
| 12 | 148 | 1156 | 24 | 543 |

### 5.9 · 3 rows

| customer_type | online_pct | phone_pct | counter_pct |
|---|---|---|---|
| fleet | 78.94 | 21.06 | 0.00 |
| retail | 41.22 | 7.47 | 51.30 |
| workshop | 49.38 | 45.67 | 4.94 |

### 5.10 · 3 rows

| metric | value |
|---|---|
| parts_in_stock | 78 |
| parts_out_of_stock | 22 |
| pieces_total | 5192 |

## Day 6: Subqueries and CTEs

### 6.1 · 4 rows

| list_currency_code | parts_above_avg |
|---|---|
| EUR | 13 |
| GBP | 9 |
| PLN | 8 |
| USD | 6 |

### 6.2 · 1 row

| orders_with_6_plus_lines |
|---|
| 358 |

### 6.3 · 23 rows

| customer_id | customer_name | last_order_date |
|---|---|---|
| 19 | Mazur Spares | 2024-01-23 |
| 69 | Leipzig Car Clinic | 2024-12-03 |
| 86 | de Jong Motor Works | 2024-12-16 |
| 112 | Poznań Auto Repair 3 | 2024-06-21 |
| 114 | Gdańsk Auto Store | 2024-09-19 |
| 118 | Wrocław Auto Repair | 2024-08-20 |
| 166 | Parts Corner Rotterdam 2 | 2024-12-19 |
| 234 | Thomas Car Parts 2 | 2024-03-19 |
| 253 | Utrecht Auto Repair | 2024-12-19 |
| 258 | Taylor Motor Works 3 | 2024-07-11 |
| 261 | Hoffmann Motor Works | 2024-11-07 |
| 266 | Leeds Auto Repair 2 | 2024-05-20 |
| 288 | Łódź Car Clinic | 2024-04-11 |
| 291 | Munich Auto Repair 2 | 2024-10-17 |
| 301 | Leeds Taxi Fleet 2 | 2024-10-21 |
| 307 | Parts Corner Milwaukee 3 | 2024-10-28 |
| 323 | Parts Corner Milwaukee 4 | 2024-12-20 |
| 343 | Birmingham Auto Store | 2024-11-13 |
| 365 | Anderson Motor Works | 2024-06-13 |
| 366 | Hamburg Taxi Fleet | 2024-12-06 |
| 373 | Bristol Taxi Fleet | 2024-08-19 |
| 376 | Wagner Spares 3 | 2024-12-10 |
| 394 | Walker Spares | 2024-05-14 |

### 6.4 · 3 rows

| customer_type | orders | avg_order_eur |
|---|---|---|
| fleet | 3658 | 581.77 |
| workshop | 7420 | 228.66 |
| retail | 2866 | 159.16 |

### 6.5 · 1 row

| customers_above_2x | share_of_revenue_pct |
|---|---|
| 51 | 52.06 |

### 6.6 · 12 rows

| category_group | part_id | part_name | revenue_eur |
|---|---|---|---|
| Body | 91 | Hybrid Wiper Blade Set | 61663.34 |
| Brakes | 92 | Drilled Performance Brake Disc | 92266.77 |
| Climate Control | 17 | Air Conditioning Compressor | 84976.42 |
| Cooling | 15 | Engine Cooling Radiator | 82971.64 |
| Drivetrain | 67 | Clutch Release Bearing | 97544.16 |
| Electrical | 55 | Start-Stop Starter Motor | 80059.22 |
| Engine | 65 | Variable Geometry Turbocharger | 110484.28 |
| Exhaust | 42 | Lambda Sensor, Downstream | 59542.33 |
| Filters | 68 | Anti-Allergen Cabin Filter | 67295.11 |
| Lighting | 22 | LED Headlight, Left | 70216.27 |
| Steering | 45 | Inner Tie Rod | 19010.81 |
| Suspension | 29 | Front Right Control Arm | 63712.45 |

### 6.7 · 1 row

| vehicles |
|---|
| 52 |

### 6.8 · 15 rows

| year_month | revenue_eur | year_avg_eur |
|---|---|---|
| 2024-01 | 174335.51 | 159871.63 |
| 2024-02 | 168564.80 | 159871.63 |
| 2024-04 | 164140.05 | 159871.63 |
| 2024-05 | 168287.94 | 159871.63 |
| 2024-07 | 178862.42 | 159871.63 |
| 2024-10 | 187275.81 | 159871.63 |
| 2024-11 | 176872.29 | 159871.63 |
| 2025-01 | 198691.70 | 196869.15 |
| 2025-03 | 206981.92 | 196869.15 |
| 2025-05 | 207456.98 | 196869.15 |
| 2025-06 | 197622.08 | 196869.15 |
| 2025-07 | 203198.82 | 196869.15 |
| 2025-09 | 203529.03 | 196869.15 |
| 2025-10 | 229356.60 | 196869.15 |
| 2025-11 | 220468.05 | 196869.15 |

### 6.9 · 37 rows

| customer_id | customer_name | revenue_2024 | revenue_2025 | change_pct |
|---|---|---|---|---|
| 302 | van Dijk Motor Works | 9559.78 | 264.23 | -97.24 |
| 146 | Parts Corner Poznań | 1579.58 | 58.85 | -96.27 |
| 371 | Amsterdam Auto Store 2 | 641.57 | 26.68 | -95.84 |
| 167 | Hall Garage | 11117.43 | 527.16 | -95.26 |
| 171 | London Taxi Fleet | 35976.25 | 4151.77 | -88.46 |
| 361 | Müller Motor Works | 24272.77 | 2930.86 | -87.93 |
| 51 | St. Louis Auto Repair 2 | 7224.03 | 905.77 | -87.46 |
| 172 | Hughes Car Parts | 807.84 | 106.02 | -86.88 |
| 341 | Smith Spares 3 | 389.88 | 57.05 | -85.37 |
| 63 | Brown Spares | 1167.83 | 179.96 | -84.59 |
| 207 | Columbus Auto Store 2 | 2855.09 | 486.21 | -82.97 |
| 46 | Bristol Car Clinic | 540.04 | 97.25 | -81.99 |
| 324 | Bristol Auto Store | 1131.18 | 212.56 | -81.21 |
| 26 | Hall Motor Works | 2534.80 | 485.66 | -80.84 |
| 259 | Szymański Garage | 3211.26 | 668.82 | -79.17 |
| 214 | Smit Car Parts | 339.33 | 71.21 | -79.01 |
| 124 | Bakker Garage | 2800.68 | 740.63 | -73.56 |
| 383 | Zieliński Spares | 2000.14 | 563.25 | -71.84 |
| 347 | Parts Corner Birmingham 2 | 1269.13 | 426.61 | -66.39 |
| 176 | Wright & Sons Service | 6644.18 | 2424.68 | -63.51 |
| 23 | Frankfurt Auto Repair | 1212.61 | 472.50 | -61.03 |
| 243 | Davis Spares | 3122.67 | 1235.05 | -60.45 |
| 191 | Poznań Car Clinic | 4326.53 | 1713.86 | -60.39 |
| 202 | Wrocław Car Clinic 2 | 4120.73 | 1769.79 | -57.05 |
| 141 | Evans Motor Works | 15922.56 | 6854.07 | -56.95 |
| 419 | Munich Car Clinic 2 | 721.99 | 313.30 | -56.61 |
| 283 | Mulder Garage 2 | 940.94 | 412.27 | -56.19 |
| 72 | Hughes Garage | 984.39 | 439.01 | -55.40 |
| 240 | Cologne Auto Store 2 | 1256.72 | 583.24 | -53.59 |
| 49 | Chicago Car Clinic | 3188.33 | 1527.32 | -52.10 |
| 409 | Parts Corner Poznań 2 | 2669.94 | 1307.07 | -51.04 |
| 265 | Parts Corner Indianapolis | 3356.31 | 1650.29 | -50.83 |
| 135 | Garcia Spares | 3952.57 | 1945.51 | -50.78 |
| 159 | Milwaukee Auto Repair 2 | 3538.34 | 1745.70 | -50.66 |
| 106 | Mazur Spares 2 | 2868.01 | 1419.85 | -50.49 |
| 134 | Dąbrowski Motor Works | 3140.37 | 1564.68 | -50.18 |
| 65 | Wiśniewski & Sons Service | 2248.91 | 1122.73 | -50.08 |

### 6.10 · 10 rows

| part_id | part_name | added_to_catalog | first_order_date | days_to_first_order |
|---|---|---|---|---|
| 27 | LED Headlight, Right | 2025-02-15 | 2025-03-05 | 18 |
| 35 | Turbocharger with Gasket Set | 2025-09-24 | 2025-10-06 | 12 |
| 79 | Exhaust Temperature Sensor | 2024-06-17 | 2024-06-24 | 7 |
| 9 | Vented Front Brake Disc | 2025-04-06 | 2025-04-11 | 5 |
| 16 | Alternator 140 A | 2025-03-14 | 2025-03-18 | 4 |
| 31 | Pencil Ignition Coil | 2024-11-29 | 2024-12-03 | 4 |
| 53 | Halogen Headlight, Left | 2025-07-19 | 2025-07-23 | 4 |
| 83 | Gas-Pressure Rear Shock Absorber | 2024-08-22 | 2024-08-26 | 4 |
| 6 | Lambda Sensor, Upstream | 2025-04-08 | 2025-04-11 | 3 |
| 40 | Rear Shock Absorber | 2024-11-03 | 2024-11-06 | 3 |

## Day 7: Window functions: ranking and totals

### 7.1 · 12 rows

| category_group | revenue_eur | revenue_rank |
|---|---|---|
| Engine | 708064.91 | 1 |
| Brakes | 596030.05 | 2 |
| Electrical | 590506.12 | 3 |
| Filters | 483425.60 | 4 |
| Suspension | 373406.35 | 5 |
| Drivetrain | 358762.19 | 6 |
| Cooling | 358301.04 | 7 |
| Body | 287496.30 | 8 |
| Lighting | 156000.88 | 9 |
| Exhaust | 151093.72 | 10 |
| Climate Control | 149479.50 | 11 |
| Steering | 68322.72 | 12 |

### 7.2 · 7 rows

| order_number | ordered_at | order_status | order_seq |
|---|---|---|---|
| SO-2024-002372 | 2024-05-07 06:51:35 | completed | 1 |
| SO-2024-006691 | 2024-12-13 09:30:15 | completed | 2 |
| SO-2025-001581 | 2025-03-17 11:44:00 | completed | 3 |
| SO-2025-002571 | 2025-04-29 14:59:15 | completed | 4 |
| SO-2025-002632 | 2025-05-02 07:25:36 | completed | 5 |
| SO-2025-004776 | 2025-08-18 19:44:27 | completed | 6 |
| SO-2025-006447 | 2025-11-01 08:15:53 | completed | 7 |

### 7.3 · 5 rows

| country_name | revenue_eur | share_pct |
|---|---|---|
| United States | 1190070.88 | 27.80 |
| United Kingdom | 1032347.65 | 24.12 |
| Poland | 727338.79 | 16.99 |
| Germany | 692271.92 | 16.17 |
| Netherlands | 638860.14 | 14.92 |

### 7.4 · 36 rows

| category_group | position | part_id | part_name | revenue_eur |
|---|---|---|---|---|
| Body | 1 | 91 | Hybrid Wiper Blade Set | 61663.34 |
| Body | 2 | 5 | Heated Door Mirror, Left | 46200.17 |
| Body | 3 | 58 | Power-Folding Door Mirror, Left | 45362.42 |
| Brakes | 1 | 92 | Drilled Performance Brake Disc | 92266.77 |
| Brakes | 2 | 61 | Coated Front Brake Disc | 91030.13 |
| Brakes | 3 | 72 | Low-Dust Ceramic Brake Pad Set | 80628.47 |
| Climate Control | 1 | 17 | Air Conditioning Compressor | 84976.42 |
| Climate Control | 2 | 71 | Air Conditioning Compressor with Clutch | 53032.28 |
| Climate Control | 3 | 81 | Variable Displacement AC Compressor | 9871.81 |
| Cooling | 1 | 15 | Engine Cooling Radiator | 82971.64 |
| Cooling | 2 | 90 | Auxiliary Coolant Pump | 52968.47 |
| Cooling | 3 | 2 | Water Pump | 49540.39 |
| Drivetrain | 1 | 67 | Clutch Release Bearing | 97544.16 |
| Drivetrain | 2 | 82 | Reinforced Clutch Kit | 92549.31 |
| Drivetrain | 3 | 32 | Clutch Kit with Dual-Mass Flywheel | 88994.22 |
| Electrical | 1 | 55 | Start-Stop Starter Motor | 80059.22 |
| Electrical | 2 | 43 | Starter Motor 2.0 kW | 78043.93 |
| Electrical | 3 | 46 | Starter Battery 60 Ah | 76690.97 |
| Engine | 1 | 65 | Variable Geometry Turbocharger | 110484.28 |
| Engine | 2 | 97 | Electronic Turbocharger Actuator | 92284.43 |
| Engine | 3 | 63 | Ignition Coil with Connector | 85977.72 |
| Exhaust | 1 | 42 | Lambda Sensor, Downstream | 59542.33 |
| Exhaust | 2 | 79 | Exhaust Temperature Sensor | 44031.52 |
| Exhaust | 3 | 6 | Lambda Sensor, Upstream | 24195.89 |
| Filters | 1 | 68 | Anti-Allergen Cabin Filter | 67295.11 |
| Filters | 2 | 49 | Diesel Fuel Filter with Water Separator | 63560.06 |
| Filters | 3 | 1 | Engine Air Filter | 60620.72 |
| Lighting | 1 | 22 | LED Headlight, Left | 70216.27 |
| Lighting | 2 | 76 | Halogen Headlight, Right | 62606.00 |
| Lighting | 3 | 27 | LED Headlight, Right | 14316.34 |
| Steering | 1 | 45 | Inner Tie Rod | 19010.81 |
| Steering | 2 | 64 | Steering Rack Boot Kit | 18279.02 |
| Steering | 3 | 80 | Stabilizer Link | 17543.48 |
| Suspension | 1 | 29 | Front Right Control Arm | 63712.45 |
| Suspension | 2 | 12 | Front Left Control Arm | 54173.52 |
| Suspension | 3 | 96 | Control Arm Repair Kit | 50601.51 |

### 7.5 · 12 rows

| year_month | revenue_eur | running_total_eur |
|---|---|---|
| 2025-01 | 198691.70 | 198691.70 |
| 2025-02 | 162975.99 | 361667.69 |
| 2025-03 | 206981.92 | 568649.61 |
| 2025-04 | 192796.34 | 761445.95 |
| 2025-05 | 207456.98 | 968902.93 |
| 2025-06 | 197622.08 | 1166525.01 |
| 2025-07 | 203198.82 | 1369723.83 |
| 2025-08 | 164438.29 | 1534162.12 |
| 2025-09 | 203529.03 | 1737691.15 |
| 2025-10 | 229356.60 | 1967047.75 |
| 2025-11 | 220468.05 | 2187515.80 |
| 2025-12 | 174913.99 | 2362429.79 |

### 7.6 · 10 rows

| country_code | customer_name | orders | order_rank |
|---|---|---|---|
| DE | Wagner Logistics | 154 | 1 |
| DE | Leipzig Car Clinic 2 | 130 | 2 |
| GB | Evans Garage 2 | 167 | 1 |
| GB | Walker Motor Works | 132 | 2 |
| NL | Utrecht Van Rental | 234 | 1 |
| NL | Amsterdam Auto Repair 2 | 205 | 2 |
| PL | Kowalski Motor Works 2 | 100 | 1 |
| PL | Poznań Taxi Fleet | 93 | 2 |
| US | Detroit Van Rental | 282 | 1 |
| US | Indianapolis Van Rental | 257 | 2 |

### 7.7 · 4 rows

| quartile | customers | min_revenue_eur | max_revenue_eur | total_revenue_eur |
|---|---|---|---|---|
| 1 | 104 | 11437.30 | 154402.63 | 3015001.66 |
| 2 | 104 | 5068.63 | 11362.11 | 780452.75 |
| 3 | 104 | 2083.24 | 5047.49 | 370637.60 |
| 4 | 104 | 23.00 | 2079.66 | 114797.37 |

### 7.8 · 1 row

| customers_for_80_pct | customers_total | pct_of_customers |
|---|---|---|
| 149 | 416 | 35.82 |

### 7.9 · 10 rows

| customer_id | orders | biggest_order_eur | revenue_eur | biggest_share_pct |
|---|---|---|---|---|
| 172 | 8 | 595.20 | 913.86 | 65.13 |
| 22 | 6 | 1024.57 | 1675.25 | 61.16 |
| 371 | 6 | 403.25 | 668.25 | 60.34 |
| 214 | 5 | 222.19 | 410.54 | 54.12 |
| 285 | 7 | 845.81 | 1625.94 | 52.02 |
| 341 | 6 | 218.53 | 446.93 | 48.90 |
| 209 | 6 | 789.12 | 1843.15 | 42.81 |
| 52 | 8 | 619.80 | 1491.51 | 41.56 |
| 410 | 6 | 240.17 | 582.91 | 41.20 |
| 94 | 9 | 402.56 | 989.67 | 40.68 |

### 7.10 · 10 rows

| part_id | part_name | pieces | pct_rank |
|---|---|---|---|
| 86 | Iridium Spark Plug Set of 4 | 3546 | 1.000 |
| 73 | All-Season Wiper Blade Set | 2407 | 0.990 |
| 20 | Flat Wiper Blade Set | 2288 | 0.980 |
| 59 | Long-Life Oil Filter Cartridge | 2227 | 0.970 |
| 19 | Iridium Spark Plug | 2157 | 0.960 |
| 85 | Cabin Filter Twin Pack | 2147 | 0.949 |
| 28 | Platinum Spark Plug | 2017 | 0.939 |
| 98 | Oil Filter Kit with Drain Plug | 1951 | 0.929 |
| 91 | Hybrid Wiper Blade Set | 1378 | 0.919 |
| 68 | Anti-Allergen Cabin Filter | 1111 | 0.909 |

## Day 8: Window functions: time series

### 8.1 · 12 rows

| year_month | revenue_eur | previous_month_eur |
|---|---|---|
| 2025-01 | 198691.70 | 120838.32 |
| 2025-02 | 162975.99 | 198691.70 |
| 2025-03 | 206981.92 | 162975.99 |
| 2025-04 | 192796.34 | 206981.92 |
| 2025-05 | 207456.98 | 192796.34 |
| 2025-06 | 197622.08 | 207456.98 |
| 2025-07 | 203198.82 | 197622.08 |
| 2025-08 | 164438.29 | 203198.82 |
| 2025-09 | 203529.03 | 164438.29 |
| 2025-10 | 229356.60 | 203529.03 |
| 2025-11 | 220468.05 | 229356.60 |
| 2025-12 | 174913.99 | 220468.05 |

### 8.2 · 6 rows

| year_month | revenue_eur | previous_month_eur | change_pct |
|---|---|---|---|
| 2025-02 | 162975.99 | 198691.70 | -17.98 |
| 2025-04 | 192796.34 | 206981.92 | -6.85 |
| 2025-06 | 197622.08 | 207456.98 | -4.74 |
| 2025-08 | 164438.29 | 203198.82 | -19.08 |
| 2025-11 | 220468.05 | 229356.60 | -3.88 |
| 2025-12 | 174913.99 | 220468.05 | -20.66 |

### 8.3 · 12 rows

| month | revenue_2024 | revenue_2025 | yoy_pct |
|---|---|---|---|
| 1 | 174335.51 | 198691.70 | 13.97 |
| 2 | 168564.80 | 162975.99 | -3.32 |
| 3 | 141380.95 | 206981.92 | 46.40 |
| 4 | 164140.05 | 192796.34 | 17.46 |
| 5 | 168287.94 | 207456.98 | 23.28 |
| 6 | 149516.96 | 197622.08 | 32.17 |
| 7 | 178862.42 | 203198.82 | 13.61 |
| 8 | 128607.15 | 164438.29 | 27.86 |
| 9 | 159777.39 | 203529.03 | 27.38 |
| 10 | 187275.81 | 229356.60 | 22.47 |
| 11 | 176872.29 | 220468.05 | 24.65 |
| 12 | 120838.32 | 174913.99 | 44.75 |

### 8.4 · 31 rows

| full_date | orders | avg_7_days |
|---|---|---|
| 2025-12-01 | 27 | 24.43 |
| 2025-12-02 | 31 | 24.00 |
| 2025-12-03 | 26 | 21.71 |
| 2025-12-04 | 21 | 21.14 |
| 2025-12-05 | 21 | 20.43 |
| 2025-12-06 | 12 | 20.00 |
| 2025-12-07 | 2 | 20.00 |
| 2025-12-08 | 28 | 20.14 |
| 2025-12-09 | 40 | 21.43 |
| 2025-12-10 | 19 | 20.43 |
| 2025-12-11 | 31 | 21.86 |
| 2025-12-12 | 21 | 21.86 |
| 2025-12-13 | 11 | 21.71 |
| 2025-12-14 | 4 | 22.00 |
| 2025-12-15 | 34 | 22.86 |
| 2025-12-16 | 25 | 20.71 |
| 2025-12-17 | 24 | 21.43 |
| 2025-12-18 | 22 | 20.14 |
| 2025-12-19 | 22 | 20.29 |
| 2025-12-20 | 8 | 19.86 |
| 2025-12-21 | 0 | 19.29 |
| 2025-12-22 | 29 | 18.57 |
| 2025-12-23 | 23 | 18.29 |
| 2025-12-24 | 1 | 15.00 |
| 2025-12-25 | 1 | 12.00 |
| 2025-12-26 | 2 | 9.14 |
| 2025-12-27 | 9 | 9.29 |
| 2025-12-28 | 5 | 10.00 |
| 2025-12-29 | 27 | 9.71 |
| 2025-12-30 | 24 | 9.86 |
| 2025-12-31 | 1 | 9.86 |

### 8.5 · 3 rows

| customer_type | gaps | avg_gap_days |
|---|---|---|
| fleet | 3774 | 8.83 |
| retail | 2910 | 22.34 |
| workshop | 7563 | 16.02 |

### 8.6 · 1 row

| customers_with_2_orders | second_within_30_days | pct |
|---|---|---|
| 408 | 295 | 72.30 |

### 8.7 · 3 rows

| streak_start | streak_end | days |
|---|---|---|
| 2025-06-02 | 2025-12-20 | 202 |
| 2025-02-24 | 2025-05-31 | 97 |
| 2024-05-06 | 2024-07-27 | 83 |

### 8.8 · 12 rows

| category_group | q3_eur | q4_eur | change_pct |
|---|---|---|---|
| Lighting | 18624.65 | 25355.68 | 36.14 |
| Body | 35415.46 | 47507.59 | 34.14 |
| Engine | 95722.90 | 118821.18 | 24.13 |
| Filters | 72501.44 | 87159.84 | 20.22 |
| Electrical | 73457.68 | 85896.37 | 16.93 |
| Brakes | 76656.28 | 87914.95 | 14.69 |
| Steering | 8230.76 | 9228.71 | 12.12 |
| Exhaust | 25517.49 | 25723.51 | 0.81 |
| Drivetrain | 31587.23 | 30902.04 | -2.17 |
| Suspension | 59112.30 | 50064.29 | -15.31 |
| Cooling | 52506.61 | 41008.07 | -21.90 |
| Climate Control | 21833.34 | 15156.41 | -30.58 |

### 8.9 · 1 row

| passed_on | revenue_2024_eur | running_2025_eur |
|---|---|---|
| 2025-10-24 | 1918459.59 | 1923451.06 |

### 8.10 · 1 row

| comebacks | customers |
|---|---|
| 47 | 44 |

## Day 9: Customers and history

### 9.1 · 5 rows

| year | customers |
|---|---|
| 2021 | 84 |
| 2022 | 109 |
| 2023 | 96 |
| 2024 | 73 |
| 2025 | 54 |

### 9.2 · 8 rows

| year | quarter | active_customers |
|---|---|---|
| 2024 | 1 | 277 |
| 2024 | 2 | 292 |
| 2024 | 3 | 291 |
| 2024 | 4 | 315 |
| 2025 | 1 | 318 |
| 2025 | 2 | 332 |
| 2025 | 3 | 338 |
| 2025 | 4 | 347 |

### 9.3 · 24 rows

| first_order_month | new_customers |
|---|---|
| 2024-01 | 1 |
| 2024-02 | 6 |
| 2024-03 | 4 |
| 2024-04 | 4 |
| 2024-05 | 8 |
| 2024-06 | 9 |
| 2024-07 | 4 |
| 2024-08 | 3 |
| 2024-09 | 3 |
| 2024-10 | 8 |
| 2024-11 | 9 |
| 2024-12 | 5 |
| 2025-01 | 7 |
| 2025-02 | 5 |
| 2025-03 | 6 |
| 2025-04 | 6 |
| 2025-05 | 4 |
| 2025-06 | 6 |
| 2025-07 | 4 |
| 2025-08 | 5 |
| 2025-09 | 10 |
| 2025-10 | 8 |
| 2025-11 | 1 |
| 2025-12 | 1 |

### 9.4 · 1 row

| lost_customers | their_revenue_2024_eur |
|---|---|
| 47 | 235120.43 |

### 9.5 · 8 rows

| year | currency_code | lines | avg_unit_price | min_unit_price | max_unit_price |
|---|---|---|---|---|---|
| 2024 | EUR | 253 | 8.19 | 8.19 | 8.19 |
| 2024 | GBP | 237 | 7.09 | 6.86 | 7.20 |
| 2024 | PLN | 160 | 34.89 | 34.17 | 36.02 |
| 2024 | USD | 181 | 8.90 | 8.74 | 9.01 |
| 2025 | EUR | 249 | 8.54 | 8.54 | 8.54 |
| 2025 | GBP | 179 | 7.72 | 7.60 | 8.02 |
| 2025 | PLN | 150 | 36.03 | 35.17 | 36.75 |
| 2025 | USD | 187 | 9.21 | 9.06 | 9.34 |

### 9.6 · 22 rows

| part_id | part_name | avg_monthly_pieces_2025 |
|---|---|---|
| 73 | All-Season Wiper Blade Set | 200.58 |
| 25 | Oil Filter Cartridge | 74.83 |
| 49 | Diesel Fuel Filter with Water Separator | 73.83 |
| 36 | Solid Rear Brake Disc | 61.58 |
| 8 | Ignition Coil | 55.08 |
| 37 | Rear Brake Pad Set | 48.42 |
| 31 | Pencil Ignition Coil | 47.08 |
| 4 | Cabin Pollen Filter | 28.33 |
| 70 | Rear Upper Control Arm | 26.92 |
| 57 | NOx Sensor | 22.00 |
| 5 | Heated Door Mirror, Left | 21.17 |
| 33 | Front Right Brake Caliper | 19.25 |
| 18 | Front Shock Absorber | 19.17 |
| 51 | Rear Left Brake Caliper with Parking Brake | 14.75 |
| 46 | Starter Battery 60 Ah | 14.00 |
| 48 | Radiator with Mounting Kit | 12.58 |
| 52 | Adaptive Front Shock Absorber | 9.50 |
| 13 | Timing Belt Kit | 9.00 |
| 67 | Clutch Release Bearing | 7.00 |
| 71 | Air Conditioning Compressor with Clutch | 5.42 |
| 35 | Turbocharger with Gasket Set | 0.50 |
| 41 | Electric Air Conditioning Compressor | 0.42 |

### 9.7 · 8 rows

| cohort | customers | q1_pct | q2_pct | q3_pct | q4_pct |
|---|---|---|---|---|---|
| 2024-Q1 | 11 | 90.91 | 81.82 | 81.82 | 72.73 |
| 2024-Q2 | 21 | 85.71 | 80.95 | 76.19 | 80.95 |
| 2024-Q3 | 10 | 100.00 | 90.00 | 90.00 | 90.00 |
| 2024-Q4 | 22 | 68.18 | 86.36 | 86.36 | 81.82 |
| 2025-Q1 | 18 | 94.44 | 94.44 | 100.00 | NULL |
| 2025-Q2 | 16 | 81.25 | 81.25 | NULL | NULL |
| 2025-Q3 | 19 | 89.47 | NULL | NULL | NULL |
| 2025-Q4 | 10 | NULL | NULL | NULL | NULL |

### 9.8 · 4 rows

| segment | customers | revenue_eur |
|---|---|---|
| champions | 94 | 2349890.17 |
| others | 259 | 1452239.96 |
| at_risk | 29 | 368373.03 |
| new_or_promising | 34 | 110386.22 |

### 9.9 · 3 rows

| currency_code | lowest_month | lowest_rate | highest_month | highest_rate | range_pct |
|---|---|---|---|---|---|
| GBP | 2025-12 | 1.064800 | 2024-04 | 1.193700 | 12.11 |
| PLN | 2024-06 | 0.227300 | 2025-07 | 0.242900 | 6.86 |
| USD | 2024-11 | 0.908300 | 2025-04 | 0.943100 | 3.83 |

### 9.10 · 1 row

| revenue_2025_eur | at_jan_2024_rates_eur | fx_effect_eur |
|---|---|---|
| 2362429.79 | 2399953.78 | -37523.99 |

## Day 10: Business cases

### 10.1 · 1 row

| revenue_eur | orders | customers | avg_order_eur | return_rate_pct | online_share_pct |
|---|---|---|---|---|---|
| 2362429.79 | 7365 | 393 | 320.76 | 2.87 | 58.20 |

### 10.2 · 40 rows

| part_id | part_name | quantity_on_hand | avg_daily_pieces | days_of_cover | supplier_lead_time_days |
|---|---|---|---|---|---|
| 4 | Cabin Pollen Filter | 0 | 2.478 | 0.0 | 4 |
| 5 | Heated Door Mirror, Left | 0 | 0.728 | 0.0 | 6 |
| 8 | Ignition Coil | 0 | 1.402 | 0.0 | 5 |
| 13 | Timing Belt Kit | 0 | 0.652 | 0.0 | 7 |
| 18 | Front Shock Absorber | 0 | 0.587 | 0.0 | 5 |
| 25 | Oil Filter Cartridge | 0 | 3.467 | 0.0 | 3 |
| 31 | Pencil Ignition Coil | 0 | 1.946 | 0.0 | 5 |
| 33 | Front Right Brake Caliper | 0 | 0.783 | 0.0 | 21 |
| 35 | Turbocharger with Gasket Set | 0 | 0.065 | 0.0 | 21 |
| 36 | Solid Rear Brake Disc | 0 | 1.783 | 0.0 | 3 |
| 37 | Rear Brake Pad Set | 0 | 2.685 | 0.0 | 2 |
| 41 | Electric Air Conditioning Compressor | 0 | 0.054 | 0.0 | 6 |
| 46 | Starter Battery 60 Ah | 0 | 0.457 | 0.0 | 21 |
| 48 | Radiator with Mounting Kit | 0 | 0.576 | 0.0 | 3 |
| 49 | Diesel Fuel Filter with Water Separator | 0 | 2.120 | 0.0 | 4 |
| 51 | Rear Left Brake Caliper with Parking Brake | 0 | 0.543 | 0.0 | 21 |
| 52 | Adaptive Front Shock Absorber | 0 | 0.348 | 0.0 | 5 |
| 57 | NOx Sensor | 0 | 0.793 | 0.0 | 6 |
| 67 | Clutch Release Bearing | 0 | 0.098 | 0.0 | 3 |
| 70 | Rear Upper Control Arm | 0 | 0.880 | 0.0 | 6 |
| 71 | Air Conditioning Compressor with Clutch | 0 | 0.120 | 0.0 | 21 |
| 73 | All-Season Wiper Blade Set | 0 | 8.674 | 0.0 | 21 |
| 86 | Iridium Spark Plug Set of 4 | 3 | 8.739 | 0.3 | 2 |
| 56 | Nickel Spark Plug | 1 | 1.804 | 0.6 | 3 |
| 19 | Iridium Spark Plug | 9 | 4.522 | 2.0 | 21 |
| 72 | Low-Dust Ceramic Brake Pad Set | 4 | 1.978 | 2.0 | 4 |
| 89 | Engine Air Filter, Dust Protect | 8 | 3.924 | 2.0 | 21 |
| 84 | Door Mirror Glass, Right | 3 | 1.359 | 2.2 | 3 |
| 66 | Battery Cooling Radiator | 1 | 0.413 | 2.4 | 6 |
| 47 | Rear Wiper Blade | 14 | 4.967 | 2.8 | 4 |
| 55 | Start-Stop Starter Motor | 2 | 0.620 | 3.2 | 4 |
| 59 | Long-Life Oil Filter Cartridge | 18 | 5.522 | 3.3 | 6 |
| 87 | Heavy-Duty Front Brake Pad Set | 9 | 2.239 | 4.0 | 6 |
| 63 | Ignition Coil with Connector | 7 | 1.565 | 4.5 | 21 |
| 3 | Diesel Fuel Filter | 19 | 2.826 | 6.7 | 7 |
| 42 | Lambda Sensor, Downstream | 3 | 0.446 | 6.7 | 7 |
| 53 | Halogen Headlight, Left | 1 | 0.130 | 7.7 | 21 |
| 68 | Anti-Allergen Cabin Filter | 22 | 2.511 | 8.8 | 21 |
| 50 | Spin-On Oil Filter | 11 | 0.804 | 13.7 | 21 |
| 54 | Diesel Fuel Filter Insert | 38 | 2.304 | 16.5 | 21 |

### 10.3 · 10 rows

| part_a | part_b | orders_together |
|---|---|---|
| 64 | 73 | 257 |
| 73 | 85 | 254 |
| 73 | 86 | 220 |
| 45 | 73 | 217 |
| 64 | 85 | 207 |
| 45 | 64 | 197 |
| 73 | 98 | 189 |
| 64 | 86 | 188 |
| 73 | 80 | 188 |
| 85 | 86 | 187 |

### 10.4 · 10 rows

| part_id | part_name | added_to_catalog | revenue_first_90_days_eur |
|---|---|---|---|
| 61 | Coated Front Brake Disc | 2024-03-05 | 16651.20 |
| 67 | Clutch Release Bearing | 2024-01-25 | 15959.53 |
| 28 | Platinum Spark Plug | 2024-07-24 | 14035.53 |
| 22 | LED Headlight, Left | 2024-03-26 | 13733.64 |
| 19 | Iridium Spark Plug | 2024-08-13 | 12305.85 |
| 9 | Vented Front Brake Disc | 2025-04-06 | 12258.49 |
| 7 | Front Left Brake Caliper | 2025-01-08 | 11088.73 |
| 40 | Rear Shock Absorber | 2024-11-03 | 10850.47 |
| 42 | Lambda Sensor, Downstream | 2024-03-05 | 10816.07 |
| 8 | Ignition Coil | 2024-07-21 | 10779.77 |

### 10.5 · 5 rows

| country_code | customers | top5_revenue_eur | country_revenue_eur | top5_share_pct |
|---|---|---|---|---|
| NL | 49 | 323154.34 | 638860.14 | 50.58 |
| US | 86 | 526555.79 | 1190070.88 | 44.25 |
| DE | 84 | 225109.29 | 692271.92 | 32.52 |
| PL | 93 | 183330.38 | 727338.79 | 25.21 |
| GB | 104 | 222798.66 | 1032347.65 | 21.58 |

### 10.6 · 12 rows

| category_group | peak_month | peak_index |
|---|---|---|
| Climate Control | 7 | 1.75 |
| Lighting | 4 | 1.59 |
| Electrical | 1 | 1.48 |
| Exhaust | 5 | 1.48 |
| Cooling | 6 | 1.43 |
| Engine | 10 | 1.40 |
| Body | 11 | 1.39 |
| Filters | 10 | 1.37 |
| Steering | 3 | 1.30 |
| Drivetrain | 3 | 1.23 |
| Brakes | 5 | 1.20 |
| Suspension | 11 | 1.20 |

### 10.7 · 2 rows

| period | online_share_pct | avg_online_order_eur |
|---|---|---|
| other | 55.29 | 355.15 |
| promotion | 56.06 | 320.42 |

### 10.8 · 15 rows

| customer_id | customer_name | orders | returned_orders | return_rate_pct |
|---|---|---|---|---|
| 197 | Birmingham Auto Repair 2 | 26 | 4 | 15.38 |
| 205 | Chicago Car Clinic 2 | 92 | 13 | 14.13 |
| 70 | Johnson Transport | 26 | 3 | 11.54 |
| 184 | Gdańsk Van Rental | 27 | 3 | 11.11 |
| 320 | Munich Auto Repair 4 | 20 | 2 | 10.00 |
| 290 | Milwaukee Car Clinic 2 | 31 | 3 | 9.68 |
| 381 | Detroit Car Clinic 4 | 31 | 3 | 9.68 |
| 316 | Frankfurt Auto Repair 3 | 21 | 2 | 9.52 |
| 267 | Clarke Garage | 32 | 3 | 9.38 |
| 116 | Walker Garage | 67 | 6 | 8.96 |
| 132 | Taylor Spares 2 | 23 | 2 | 8.70 |
| 300 | Parts Corner Utrecht | 23 | 2 | 8.70 |
| 200 | Taylor Garage | 36 | 3 | 8.33 |
| 380 | Eindhoven Taxi Fleet | 24 | 2 | 8.33 |
| 131 | de Boer Car Parts | 37 | 3 | 8.11 |

### 10.9 · 5 rows

| country_code | revenue_2024 | revenue_2025 | change_eur | share_of_growth_pct |
|---|---|---|---|---|
| US | 527497.20 | 662573.68 | 135076.48 | 30.42 |
| PL | 307874.07 | 419464.72 | 111590.65 | 25.13 |
| DE | 307270.44 | 385001.48 | 77731.04 | 17.51 |
| GB | 478420.28 | 553927.37 | 75507.09 | 17.01 |
| NL | 297397.60 | 341462.54 | 44064.94 | 9.93 |

### 10.10 · 3 rows

| customer_type | orders | median_order_eur | p90_order_eur |
|---|---|---|---|
| fleet | 3658 | 484.00 | 1098.97 |
| retail | 2866 | 110.74 | 356.26 |
| workshop | 7420 | 190.00 | 452.10 |
