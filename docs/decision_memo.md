The Mumbai dark-store category lead needs to set SKU-level 4-week purchase orders every cycle so that Diwali demand is met without excessive stockouts or spoilage.

\#\# Headline (E1)  
For weeks 145 to 148 (6 Oct to 2 Nov 2025), the 30 qualified SKUs forecast 87,707.21 units worth INR 34,970,763.24, within a 70,224.76 to 108,558.00 unit band; three cold-start SKUs (SKU031 to SKU033) add a separate INR 4,043,766.29 per outputs/forecast\_cold\_start.csv.

\#\# Context (E1)  
Demand is forecast at origin 144 from 144 historical weeks (2 Jan 2023 to 5 Oct 2025\) using R1 to R5 rules. Backtesting across origins 94, 113, and 134 (360 rows) shows model MAPE is 8.81% versus 16.22% for the no-uplift baseline (10.39% vs. 28.17% on festive weeks; 7.69% on non-festive weeks).

\#\# Insight (E1)  
Demand peaks in week 147 (Diwali), and the top five value SKUs of the 30 are Sugar 1kg (INR 3,449,487.32), Sunflower Oil 1L (INR 2,982,037.90), Ghee 500ml (INR 2,794,611.31), Almonds 500g (INR 1,938,768.08), and Cashews 500g (INR 1,894,293.35). Actuals sit inside the band 96.67% of the time with relative error mean 0.0192 and SD 0.1115 (Assumption: historical variance holds in week 147). Why SKU-level festive response varies beyond category multipliers is cause unknown.

\#\# Recommendation (E1)  
By 30 Sep 2025, the Mumbai category lead should lock primary replenishment toward the upper band (108,558.00 cluster units, up to 1.2377x point forecast) for high-value non-perishables and peak Diwali week 147 items, while holding perishable sweets closer to point forecast and capping cold-start SKUs to small initial buffers.  
