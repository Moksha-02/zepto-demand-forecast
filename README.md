\# Zepto SKU-Level Demand-Forecasting Model

\#\# Run Order (E5)  
1\. \`py generate\_data.py\`  
2\. \`py clean\_data.py\`  
3\. \`py run\_sql.py sql/01\_weekly\_demand.sql data/weekly\_demand.csv\`  
4\. \`py forecast.py\`  
5\. \`py run\_sql.py sql/02\_rank\_forecast.sql outputs/top3\_by\_category.csv\`  
6\. \`py backtest.py\`  
7\. \`py run\_sql.py sql/03\_cold\_start.sql outputs/cold\_start\_counts.csv\`  
8\. \`py cold\_start\_forecast.py\`

\---

\#\# A3: Data-Quality Log

\| Rule \| Cleaning Action \| Rows / Values Affected \| Verification Check Proving the Fix \|  
\| :--- \| :--- \| :--- \| :--- \|  
\| \*\*Rule 1\*\* \| Drop exact duplicate rows from dataset \| Removed 50 exact duplicate rows (30,374 \-\> 30,324 rows) \| Row count drops from 30,374 to 30,324 rows (\`df.duplicated().sum() \== 0\`) \|  
\| \*\*Rule 2\*\* \| Strip whitespace and uppercase \`sku\_id\` \| Standardized \`sku\_id\` formatting across 30,324 rows, consolidating 96 raw distinct values into 33 normalized SKU IDs \| \`df\["sku\_id"\].nunique()\` drops from 96 to 33, and \`df\["sku\_id"\].str.strip().str.upper().equals(df\["sku\_id"\])\` is \`TRUE\` \|  
\| \*\*Rule 3\*\* \| Parse selling price text into integer \`price\_inr\` \| Parsed price values across all 30,324 rows into whole-number \`price\_inr\` values (e.g., \`INR 560\`) \| \`df\["price\_inr"\].dtype\` is integer (\`int64\`) with zero parse errors or currency symbols remaining \|  
\| \*\*Rule 4\*\* \| Blank out \`units\_sold \> 1,000\` entry errors (\`NaN\`) \| Blanked 12 outlier entries exceeding 1,000 units (\`blanked=12\`) \| \`(df\["units\_sold"\].dropna() \> 1000).sum() \== 0\` across all non-blank \`units\_sold\` values \|  
\| \*\*Rule 5\*\* \| Keep remaining missing/blank \`units\_sold\` as blank (\`NaN\`), not \`0\` \| Preserved existing blanks plus the 12 Rule 4 blanks for 254 total blank \`units\_sold\` values \| \`df\["units\_sold"\].isna().sum() \== 254\`, and \`7.0 \* AVG(d.units\_sold)\` in \`sql/01\_weekly\_demand.sql\` excludes \`NULL\`s rather than treating blanks as \`0\` \|

\#\#\# Blank \`units\_sold\` Assessment (A3)  
\* \*\*Do I need this column?\*\* Yes—\`units\_sold\` is the core target metric used in \`sql/01\_weekly\_demand.sql\` (\`7.0 \* AVG(d.units\_sold)\`) to compute weekly SKU demand (\`data/weekly\_demand.csv\`, \`4,332\` rows, including \`4\` weeks each for \`SKU031\`–\`SKU033\`) and train downstream demand forecasts.  
\* \*\*What does a blank mean?\*\* A blank (\`NaN\` / \`NULL\`) in \`units\_sold\` means no valid daily sales data was recorded or retained for that SKU-day—either because the raw daily entry was missing/blank or because a value above \`1,000\` was flagged as an entry error under Rule 4 and set to blank rather than trusted as real demand.  
\* \*\*Would filling it invent information?\*\* Yes—imputing blanks with \`0\` or estimated numbers before aggregation would invent sales or non-sales behavior that is not in the data (for example, turning missing/corrupted records into false zero-demand days and pulling down \`AVG(d.units\_sold)\`), whereas keeping them blank lets \`AVG()\` average only observed days and lets downstream forecasting handle missingness explicitly.

\---

\#\# B2 & B3: Next-4-Week Forecast & Top-3 Category Rankings

\* \*\*Forecast Horizon & Totals (B2):\*\* At origin \`144\`, \`outputs/forecast\_next4w.csv\` covers \`120\` rows (\`30\` qualifying SKUs across weeks \`145\` to \`148\`), totaling \`87,707.21\` units worth \`INR 34,970,763.24\` (band: \`70,224.76\` to \`108,558.00\` units). Cold-start SKUs (\`SKU031\`, \`SKU032\`, \`SKU033\`) are excluded from the main forecast and modeled separately in \`outputs/forecast\_cold\_start.csv\`.  
\* \*\*Top-3 SKUs by 4-Week Value per Category (B3):\*\*

\| Category \| Rank \| SKU ID \| SKU Name \| 4-Week Units \| 4-Week Value (INR) \| Category 4-Week Value (INR) \| Share (%) \|  
\| :--- \| \---: \| :--- \| :--- \| \---: \| \---: \| \---: \| \---: \|  
\| Beverages \| 1 \| SKU025 \| Rose Sharbat 750ml \| 3,881.55 \| INR 1,009,204.84 \| INR 3,307,173.48 \| 30.52% \|  
\| Beverages \| 2 \| SKU024 \| Coconut Water 200ml \| 2,607.24 \| INR 860,388.74 \| INR 3,307,173.48 \| 26.02% \|  
\| Beverages \| 3 \| SKU022 \| Filter Coffee 250g \| 4,907.62 \| INR 760,680.77 \| INR 3,307,173.48 \| 23.00% \|  
\| Diyas & Decor \| 1 \| SKU012 \| Rangoli Colour Set \| 2,230.56 \| INR 1,070,670.31 \| INR 2,884,140.82 \| 37.12% \|  
\| Diyas & Decor \| 2 \| SKU011 \| Clay Diya Pack of 12 \| 1,641.46 \| INR 878,182.87 \| INR 2,884,140.82 \| 30.45% \|  
\| Diyas & Decor \| 3 \| SKU015 \| Torana Door Hanging \| 1,617.23 \| INR 363,876.34 \| INR 2,884,140.82 \| 12.62% \|  
\| Dry Fruits \| 1 \| SKU006 \| Almonds 500g \| 1,811.93 \| INR 1,938,768.08 \| INR 7,915,191.37 \| 24.49% \|  
\| Dry Fruits \| 2 \| SKU007 \| Cashews 500g \| 1,830.24 \| INR 1,894,293.35 \| INR 7,915,191.37 \| 23.93% \|  
\| Dry Fruits \| 3 \| SKU008 \| Raisins 500g \| 1,749.08 \| INR 1,609,152.36 \| INR 7,915,191.37 \| 20.33% \|  
\| Snacks \| 1 \| SKU016 \| Namkeen Mix 400g \| 6,053.98 \| INR 1,119,986.18 \| INR 3,056,078.64 \| 36.65% \|  
\| Snacks \| 2 \| SKU020 \| Masala Peanuts 200g \| 3,286.56 \| INR 591,581.14 \| INR 3,056,078.64 \| 19.36% \|  
\| Snacks \| 3 \| SKU018 \| Chakli 250g \| 4,530.72 \| INR 475,725.02 \| INR 3,056,078.64 \| 15.57% \|  
\| Staples \| 1 \| SKU029 \| Sugar 1kg \| 5,475.38 \| INR 3,449,487.32 \| INR 12,136,581.10 \| 28.42% \|  
\| Staples \| 2 \| SKU026 \| Sunflower Oil 1L \| 3,447.43 \| INR 2,982,037.90 \| INR 12,136,581.10 \| 24.57% \|  
\| Staples \| 3 \| SKU030 \| Ghee 500ml \| 4,818.30 \| INR 2,794,611.31 \| INR 12,136,581.10 \| 23.03% \|  
\| Sweets \| 1 \| SKU005 \| Rasgulla Tin 1kg \| 2,344.56 \| INR 1,582,578.82 \| INR 5,671,597.83 \| 27.90% \|  
\| Sweets \| 2 \| SKU004 \| Motichoor Ladoo 500g \| 2,830.26 \| INR 1,273,620.09 \| INR 5,671,597.83 \| 22.46% \|  
\| Sweets \| 3 \| SKU002 \| Soan Papdi 500g \| 1,520.09 \| INR 1,254,076.05 \| INR 5,671,597.83 \| 22.11% \|

\---

\#\# C1–C3: Backtest Setup, Accuracy Tables & Forecast Band

\#\#\# C1: Backtest Setup  
\* Ran \`make\_forecast\` at historical origins \`94\` (history ending \`20 Oct 2024\`), \`113\` (ending \`2 Mar 2025\`), and \`134\` (ending \`27 Jul 2025\`), saving \`360\` rows (\`3\` origins x \`30\` SKUs x \`4\` weeks) to \`outputs/backtest.csv\`.  
\* Attached actual \`weekly\_units\`, no-uplift forecast (\`baseline\_units\` alone), and \`ape\` for both using \`abs(actual \- forecast) / actual \* 100\`.

\#\#\# C2: Accuracy Tables  
Overall and festive vs. non-festive MAPE across the \`360\` backtest rows:

\| Segment \| Rows \| Model MAPE \| No-Uplift MAPE \| Takeaway \|  
\| :--- \| \---: \| \---: \| \---: \| :--- \|  
\| Overall \| 360 \| 8.81% \| 16.22% \| Festive multipliers nearly cut overall forecast error in half compared with the baseline-only forecast. \|  
\| Non-Festive (\`is\_festive\_week \= 0\`) \| 210 \| 7.69% \| 7.69% \| Model and baseline match on non-festive weeks because non-festive weeks use a multiplier of \`1.0\`. \|  
\| Festive (\`is\_festive\_week \= 1\`) \| 150 \| 10.39% \| 28.17% \| Festive multipliers cut festive-week MAPE by 17.78 percentage points versus the unadjusted baseline. \|

MAPE by category (\`60\` backtest rows per category):

\| Category \| Model MAPE \| No-Uplift MAPE \| Takeaway \|  
\| :--- \| \---: \| \---: \| :--- \|  
\| Beverages \| 7.93% \| 11.05% \| Festive multipliers lower Beverages MAPE by 3.13 percentage points over the baseline forecast. \|  
\| Diyas & Decor \| 10.07% \| 20.11% \| Festive multipliers cut Diyas & Decor MAPE nearly in half from 20.11% to 10.07%. \|  
\| Dry Fruits \| 10.10% \| 18.59% \| Festive multipliers reduce Dry Fruits MAPE by 8.50 percentage points compared with the baseline. \|  
\| Snacks \| 8.70% \| 16.27% \| Festive multipliers cut Snacks MAPE by 7.57 percentage points relative to the no-uplift baseline. \|  
\| Staples \| 8.17% \| 9.21% \| Staples show a smaller 1.04-percentage-point gain from festive uplift on top of a low baseline error. \|  
\| Sweets \| 7.92% \| 22.10% \| Festive multipliers produce the largest error reduction among categories, cutting Sweets MAPE by 14.17 percentage points. \|

\#\#\# C3: Accuracy Band  
\* Relative error \`e \= (actual \- forecast) / forecast\` over the \`360\` rows has mean \`mu \= 0.0192\` and sample standard deviation \`s \= 0.1115\`, giving band factors \`0.8007\` (\`1 \+ mu \- 1.96 \* s\`) to \`1.2377\` (\`1 \+ mu \+ 1.96 \* s\`).  
\* Empirical rule check: \`66.94%\` of \`e\` values fall within \`mu \+- 1s\` (vs. \`68%\` empirical rule) and \`96.94%\` fall within \`mu \+- 2s\` (vs. \`95%\` empirical rule), with \`96.67%\` of backtest actuals inside \`\[lower\_units, upper\_units\]\` (Assumption: future relative error variance in weeks \`145\` to \`148\` matches historical backtest origins).  
\* Added \`lower\_units\` and \`upper\_units\` to \`outputs/forecast\_next4w.csv\`.  
\* Verdict: The band captures \`96.67%\` of backtest actuals with slightly conservative upper reach (\`1.2377\`) and mild upward actual bias (\`mu \= 0.0192\`), making it practical for sizing stock bounds while watching out for festive-week SKU variance.

\---

\#\# E3: Cold-Start SKU Evaluation  
\* \*\*E3(a)–(b) Cold-Start Forecast:\*\* \`SKU031\`, \`SKU032\`, and \`SKU033\` (launched \`2025-09-08\`) each have \`n \= 2\` non-festive weeks in weeks \`133\` to \`144\`. Using each SKU's own 2-week non-festive mean as baseline and Part B's category multipliers, \`outputs/forecast\_cold\_start.csv\` (\`12\` rows) forecasts \`INR 4,043,766.29\` across weeks \`145\` to \`148\`.  
\* \*\*E3(c) Navratri Reality Check (Weeks 143 & 144):\*\*  
  \* \`SKU031\` (Sweets): Week \`143\` predicted \`764.78\` vs. actual \`886.00\` (\`APE \= 13.68%\`); Week \`144\` predicted \`764.78\` vs. actual \`718.00\` (\`APE \= 6.51%\`).  
  \* \`SKU032\` (Sweets): Week \`143\` predicted \`630.66\` vs. actual \`804.00\` (\`APE \= 21.56%\`); Week \`144\` predicted \`630.66\` vs. actual \`791.00\` (\`APE \= 20.27%\`).  
  \* \`SKU033\` (Diyas & Decor): Week \`143\` predicted \`337.40\` vs. actual \`409.00\` (\`APE \= 17.51%\`); Week \`144\` predicted \`337.40\` vs. actual \`370.00\` (\`APE \= 8.81%\`).  
\* \*\*E3(d) Trust & Interval Width:\*\* Trust forecasts for SKU031 to SKU033 far less than the 30 main SKUs because each has only \`n \= 2\` non-festive baseline weeks in 133 to 144 versus at least 4 qualifying weeks (and full history) for the 30 main SKUs. With \`n \= 2\`, a t-multiplier (\`12.71\` rather than \`1.96\`) would make each interval about \`6.5\` times wider, so these intervals are optimistic.

\---

\#\# E2: Model Card  
\* \*\*Target and horizon:\*\* Forecasts SKU-level weekly demand (\`forecast\_units\`) and value (\`value\_inr\`) for 30 qualifying SKUs across weeks \`145\` to \`148\` (6 Oct to 2 Nov 2025\) from origin \`144\` (with \`SKU031\` to \`SKU033\` handled separately in \`outputs/forecast\_cold\_start.csv\`).  
\* \*\*Data and period:\*\* Synthetic Mumbai dark-store daily sales (\`raw\_daily\_sales.csv\`, cleaned to \`30,324\` rows and \`4,332\` weekly rows in \`weekly\_demand.csv\`), \`sku\_master.csv\` (\`33\` SKUs), and \`calendar.csv\` covering \`144\` weeks (\`2 Jan 2023\` to \`5 Oct 2025\`).  
\* \*\*Method (5 lines):\*\* (1) Clean daily sales and compute weekly demand via \`R1\` (\`7.0 \* AVG(units\_sold)\`). (2) Compute \`R2\` baseline as mean \`weekly\_units\` over non-festive weeks (\`is\_festive\_week \= 0\`) in \`\[W-12, W-1\]\` requiring \`\>= 4\` weeks. (3) Compute \`R3\` festive ratios (\`weekly\_units / baseline\`) for qualifying SKUs. (4) Compute \`R4\` category-by-festival multipliers up to origin \`O\` (\`week\_no \<= O\`). (5) Forecast \`R5\` as \`baseline(O+1) \* multiplier\` (\`1.0\` if non-festive) and multiply by \`price\_inr\`.  
\* \*\*Accuracy bounds (C2 & C3):\*\* Backtest MAPE across origins \`94\`, \`113\`, and \`134\` (\`360\` rows) is \`8.81%\` vs. \`16.22%\` no-uplift (\`7.69%\` non-festive; \`10.39%\` vs. \`28.17%\` festive). Relative error \`e\` has \`mu \= 0.0192\` and \`s \= 0.1115\`, with \`66.94%\` inside \`mu \+- 1s\` (vs. \`68%\`), \`96.94%\` inside \`mu \+- 2s\` (vs. \`95%\`), and \`96.67%\` of actuals inside \`\[lower\_units, upper\_units\]\`.  
\* \*\*Drift risks and re-fit triggers:\*\* (1) Demand-level drift: watch rolling 4-week MAPE; re-fit if it exceeds \`1.5x\` backtest MAPE (\`13.22%\`). (2) Festive-multiplier drift: watch festive-week MAPE; re-fit if it exceeds \`15.0%\`. (3) Band-coverage drift: watch share of actuals inside \`\[lower\_units, upper\_units\]\`; re-fit if coverage drops below \`90.0%\`.  
\* \*\*Limitations:\*\* (1) Data is synthetic and not actual Zepto store data. (2) Each festival label has only two or three historical occurrences, limiting sample stability. (3) Cold-start SKUs (\`SKU031\` to \`SKU033\`) have short post-launch history (\`2\` non-festive weeks), and SKU-level price or stockout effects are not modeled.

\---

\#\# E5: Pasted Script Outputs

\#\#\# \`py clean\_data.py\` (A1)  
\`\`\`text  
Before cleaning: rows=30374, distinct\_sku\_id=96  
After Rule 1 \- Remove duplicate rows: rows=30324, distinct\_sku\_id=96  
After Rule 2 \- Standardize SKU IDs: rows=30324, distinct\_sku\_id=33  
After Rule 3 \- Create price\_inr: rows=30324, distinct\_sku\_id=33  
After Rule 4 \- Blanked invalid units\_sold (count=12): rows=30324, distinct\_sku\_id=33  
After Rule 5 \- Total blank units\_sold=254: rows=30324, distinct\_sku\_id=33  
Saved cleaned file: data/clean\_daily\_sales.csv (30324 rows)

\#\#\#\``` weekly_demand.csv` `` (A2)   
\`\`\`text  
sku\_id  week\_no week\_start  is\_festive\_week   festival\_label  weekly\_units  price\_inr  
SKU001        1 2023-01-02                0              NaN    182.000000        560  
SKU001        2 2023-01-09                0              NaN    157.000000        560  
SKU001        3 2023-01-16                0              NaN    149.000000        560  
SKU001        4 2023-01-23                0              NaN    161.000000        560  
SKU001        5 2023-01-30                0              NaN    158.000000        560  
SKU001        6 2023-02-06                0              NaN    171.000000        560  
SKU001        7 2023-02-13                0              NaN    173.000000        560  
SKU001        8 2023-02-20                0              NaN    186.000000        560  
SKU001        9 2023-02-27                0              NaN    144.666667        560  
SKU001       10 2023-03-06                1             Holi    281.000000        560  
SKU001       11 2023-03-13                0              NaN    154.000000        560  
SKU001       12 2023-03-20                0              NaN    157.000000        560  
SKU001       13 2023-03-27                0              NaN    149.000000        560  
SKU001       14 2023-04-03                0              NaN    167.000000        560  
SKU001       15 2023-04-10                0              NaN    154.000000        560  
SKU001       16 2023-04-17                0              NaN    186.000000        560  
SKU001       17 2023-04-24                0              NaN    179.000000        560  
SKU001       18 2023-05-01                0              NaN    181.000000        560  
SKU001       19 2023-05-08                0              NaN    199.000000        560  
SKU001       20 2023-05-15                0              NaN    169.000000        560  
   ...      ...        ...              ...              ...           ...        ...  
SKU030      137 2025-08-11                0              NaN   1207.000000        580  
SKU030      138 2025-08-18                0              NaN   1020.000000        580  
SKU030      139 2025-08-25                1 Ganesh Chaturthi   1279.833333        580  
SKU030      140 2025-09-01                0              NaN    994.000000        580  
SKU030      141 2025-09-08                0              NaN   1247.000000        580  
SKU030      142 2025-09-15                0              NaN   1185.000000        580  
SKU030      143 2025-09-22                1         Navratri   1906.000000        580  
SKU030      144 2025-09-29                1         Navratri   1224.000000        580  
SKU031      141 2025-09-08                0              NaN    571.000000        625  
SKU031      142 2025-09-15                0              NaN    655.000000        625  
SKU031      143 2025-09-22                1         Navratri    886.000000        625  
SKU031      144 2025-09-29                1         Navratri    718.000000        625  
SKU032      141 2025-09-08                0              NaN    565.000000        480  
SKU032      142 2025-09-15                0              NaN    446.000000        480  
SKU032      143 2025-09-22                1         Navratri    804.000000        480  
SKU032      144 2025-09-29                1         Navratri    791.000000        480  
SKU033      141 2025-09-08                0              NaN    274.000000        185  
SKU033      142 2025-09-15                0              NaN    335.000000        185  
SKU033      143 2025-09-22                1         Navratri    409.000000        185  
SKU033      144 2025-09-29                1         Navratri    370.000000        185

\#\#\# \``forecast.py`\` (B2)  
\`\`\`text  
Forecast saved to outputs/forecast\_next4w.csv  
Rows: 120  
Qualified SKUs: 30  
Cold-start SKUs: SKU031, SKU032, SKU033

Weekly Forecast Summary  
Week 145 \| Normal Week \| Units=17,603.72 \| Value=INR 6,908,890.53  
Week 146 \| Diwali run-up \| Units=23,751.00 \| Value=INR 9,592,994.64  
Week 147 \| Diwali \| Units=29,851.66 \| Value=INR 12,222,899.34  
Week 148 \| Post-Diwali \| Units=16,500.83 \| Value=INR 6,245,978.73

\#\#\# \``top3_by_category.csv`\` (B3)  
\`\`\`text  
category  rank\_in\_category sku\_id             sku\_name  four\_week\_units  four\_week\_value\_inr  category\_4w\_value\_inr  share\_pct  
    Beverages                 1 SKU025   Rose Sharbat 750ml          3881.55           1009204.84             3307173.48      30.52  
    Beverages                 2 SKU024  Coconut Water 200ml          2607.24            860388.74             3307173.48      26.02  
    Beverages                 3 SKU022   Filter Coffee 250g          4907.62            760680.77             3307173.48      23.00  
Diyas & Decor                 1 SKU012   Rangoli Colour Set          2230.56           1070670.31             2884140.82      37.12  
Diyas & Decor                 2 SKU011 Clay Diya Pack of 12          1641.46            878182.87             2884140.82      30.45  
Diyas & Decor                 3 SKU015  Torana Door Hanging          1617.23            363876.34             2884140.82      12.62  
   Dry Fruits                 1 SKU006         Almonds 500g          1811.93           1938768.08             7915191.37      24.49  
   Dry Fruits                 2 SKU007         Cashews 500g          1830.24           1894293.35             7915191.37      23.93  
   Dry Fruits                 3 SKU008         Raisins 500g          1749.08           1609152.36             7915191.37      20.33  
       Snacks                 1 SKU016     Namkeen Mix 400g          6053.98           1119986.18             3056078.64      36.65  
       Snacks                 2 SKU020  Masala Peanuts 200g          3286.56            591581.14             3056078.64      19.36  
       Snacks                 3 SKU018          Chakli 250g          4530.72            475725.02             3056078.64      15.57  
      Staples                 1 SKU029            Sugar 1kg          5475.38           3449487.32            12136581.10      28.42  
      Staples                 2 SKU026     Sunflower Oil 1L          3447.43           2982037.90            12136581.10      24.57  
      Staples                 3 SKU030           Ghee 500ml          4818.30           2794611.31            12136581.10      23.03  
       Sweets                 1 SKU005     Rasgulla Tin 1kg          2344.56           1582578.82             5671597.83      27.90  
       Sweets                 2 SKU004 Motichoor Ladoo 500g          2830.26           1273620.09             5671597.83      22.46  
       Sweets                 3 SKU002      Soan Papdi 500g          1520.09           1254076.05             5671597.83      22.11

\#\#\# \``backtest.py`\`(C2 & C3)   
\`\`\`text  
\=== C2 Accuracy Metrics \===  
Model MAPE : 8.81%  
Baseline MAPE : 16.22%

Festive Summary  
   is\_festive\_week  observations  model\_mape  baseline\_mape  
0                0           210    7.686127       7.686127  
1                1           150   10.391740      28.173869

Category Summary  
        category  observations  model\_mape  baseline\_mape  
0      Beverages            60    7.925616      11.053803  
1  Diyas & Decor            60   10.067400      20.108436  
2     Dry Fruits            60   10.097352      18.593338  
3         Snacks            60    8.704323      16.273520  
4        Staples            60    8.165563       9.209631  
5         Sweets            60    7.920540      22.097387

\=== C3 Confidence Band \===  
Mean Error : 0.0192  
Std Error : 0.1115  
Lower Factor : 0.8007  
Upper Factor : 1.2377  
Within 1 SD : 66.94%  
Within 2 SD : 96.94%  
Inside Forecast Band : 96.67%

\#\#\# \``cold_start_counts.csv`\` (E3)  
\`\`\`text  
sku\_id                sku\_name      category launch\_date  non\_festive\_weeks\_133\_144  
SKU031 Dark Chocolate Gift Box        Sweets  2025-09-08                          2  
SKU032   Sugar-Free Mithai Box        Sweets  2025-09-08                          2  
SKU033       Eco Clay Diya Set Diyas & Decor  2025-09-08                          2

\#\#\# \``cold_start_forecast.py`\` (E3)  
\`\`\`text  
\=== E3(d) Cold-Start Baseline Intervals \===  
SKU031 (Sweets): n=2, baseline=613.00, SD=59.40, 95% CI=\[530.68, 695.32\]  
SKU032 (Sweets): n=2, baseline=505.50, SD=84.15, 95% CI=\[388.88, 622.12\]  
SKU033 (Diyas & Decor): n=2, baseline=304.50, SD=43.13, 95% CI=\[244.72, 364.28\]

Saved outputs/forecast\_cold\_start.csv (12 rows). Cold-start 4-week total value: INR 4,043,766.29

\=== E3(c) Reality Check on Navratri Weeks 143 & 144 \===  
SKU031 (Sweets) Week 143: predicted=764.78, actual=886.00, APE=13.68%  
SKU031 (Sweets) Week 144: predicted=764.78, actual=718.00, APE=6.51%  
SKU032 (Sweets) Week 143: predicted=630.66, actual=804.00, APE=21.56%  
SKU032 (Sweets) Week 144: predicted=630.66, actual=791.00, APE=20.27%  
SKU033 (Diyas & Decor) Week 143: predicted=337.40, actual=409.00, APE=17.51%  
SKU033 (Diyas & Decor) Week 144: predicted=337.40, actual=370.00, APE=8.81%  
