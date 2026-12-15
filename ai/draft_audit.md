\# D2 Audit Review \- 2024 Diwali Week Uplift  
\#\# Draft Query Assessment  
The draft solution calculated Diwali-week uplift directly from \`raw\_daily\_sales\` by joining with \`sku\_master\` and \`calendar\`. However, the implementation violated multiple business rules (R1-R4) and used uncleaned transactional data, resulting in inaccurate baseline demand and uplift calculations.  
\#\#\# Draft Output (Raw Tables)  
\| Category \| Diwali Week Units (Week 95\) \| Draft Base Units (Weeks 83-94) \| Draft Uplift \|  
\|----------\|-----------:\|-----------:\|-----------:\|  
\| Beverages \| 3,415.0 \| 3,036.0 \| 1.12 \|  
\| Diyas & Decor \| 1,905.0 \| 1,280.0 \| 1.49 \|  
\| Dry Fruits \| 1,953.0 \| 1,192.0 \| 1.64 \|  
\| Snacks \| 4,829.0 \| 3,545.0 \| 1.36 \|  
\| Staples \| 4,112.0 \| 4,034.0 \| 1.02 \|  
\| Sweets \| 2,362.0 \| 1,600.0 \| 1.48 \|  
\---  
\#\# Defects Identified  
\#\#\# Defect 1: SKU Join Failures Due to Formatting Issues  
\*\*Issue\*\*  
The query joined \`raw\_daily\_sales.sku\_id\` directly with \`sku\_master.sku\_id\` without standardization.  
\*\*Evidence\*\*  
\- \`raw\_daily\_sales.csv\` contains \*\*2,149 rows\*\* with lowercase or whitespace-padded SKU IDs.  
\- Example: \`'sku003'\` fails to match \`'SKU003'\` in \`sku\_master\`.  
\*\*Impact\*\*  
Valid sales records were dropped during the join, understating demand.  
\*\*Fix\*\*  
Standardize SKU IDs before joining:  
\`\`\`sql  
UPPER(TRIM(sku\_id))  
\`\`\`  
\---  
\#\#\# Defect 2: Duplicate Records and Outlier Sales Quantities  
\*\*Issue\*\*  
The draft aggregated raw transactions without removing duplicates or invalid sales quantities.  
\*\*Evidence\*\*  
\- Raw rows: \*\*30,374\*\*  
\- Cleaned rows: \*\*30,324\*\*  
\- Duplicate rows removed: \*\*50\*\*  
\- Outlier records (\`units\_sold \> 1000\`): \*\*12\*\*  
Examples:  
\- SKU003 → 2,015 units  
\- SKU007 → 8,294 units  
\- SKU012 → 4,347 units  
\*\*Impact\*\*  
Aggregate demand was artificially inflated.  
\*\*Fix\*\*  
\- Remove duplicate records.  
\- Set \`units\_sold \> 1000\` to \`NULL\`.  
\- Recompute demand using cleaned data.  
\---  
\#\#\# Defect 3: Festive Weeks Included in Baseline  
\*\*Issue\*\*  
The baseline calculation used all weeks from \`83-94\` without excluding other festive periods.  
\*\*Evidence\*\*  
The following festive weeks were included:  
\| Week \| Festival \|  
\|--------\|----------\|  
\| 86 \| Raksha Bandhan \|  
\| 88 \| Ganesh Chaturthi \|  
\| 92 \| Navratri \|  
\| 93 \| Navratri \|  
\*\*Impact\*\*  
Festive demand inflated the baseline and reduced the measured Diwali uplift.  
\*\*Fix\*\*  
Restrict baseline to non-festive weeks:  
\`\`\`sql  
week\_no BETWEEN 83 AND 94  
AND is\_festive\_week \= 0  
\`\`\`  
\---  
\#\#\# Defect 4: Incorrect Weekly Demand Calculation (R1 Violation)  
\*\*Issue\*\*  
The draft used:  
\`\`\`sql  
SUM(units\_sold)  
\`\`\`  
instead of the required R1 definition:  
\`\`\`sql  
7.0 \* AVG(units\_sold)  
\`\`\`  
\*\*Evidence\*\*  
\- Cleaned data contains \*\*254 blank \`units\_sold\` values\*\*.  
\- Weekly sums undercount weeks with missing daily observations.  
\*\*Impact\*\*  
Demand becomes dependent on data availability rather than actual sales patterns.  
\*\*Fix\*\*  
Use the precomputed \`weekly\_demand\` dataset generated using:  
\`\`\`sql  
7.0 \* AVG(units\_sold)  
\`\`\`  
\---  
\#\#\# Defect 5: Incorrect Uplift Methodology (R2/R3/R4 Violation)  
\*\*Issue\*\*  
The draft calculated uplift using category-level aggregates:  
\`\`\`sql  
category\_units / category\_baseline  
\`\`\`  
instead of applying R2-R4 at the SKU level.  
\*\*Required Logic\*\*  
\*\*R2 \- Qualification\*\*  
A SKU qualifies only if it has at least \*\*4 non-festive weeks\*\* in the lookback window (\`W-12\` to \`W-1\`).  
\*\*R3 \- SKU Uplift\*\*  
\`\`\`text  
festival\_week\_units / baseline\_units  
\`\`\`  
\*\*R4 \- Category Uplift\*\*  
Average R3 multiplier across all qualifying SKUs within the category.  
\*\*Impact\*\*  
Category aggregation masked SKU-level demand behavior and produced inaccurate uplift values.  
\*\*Fix\*\*  
Calculate uplift at the SKU level first, then roll up to category level.  
\---  
\#\# Corrected Results  
The corrected analysis uses:  
\- Cleaned \`weekly\_demand\`  
\- Standardized SKU IDs  
\- Deduplicated sales records  
\- Outlier handling  
\- Non-festive baseline weeks only  
\- R1-compliant weekly demand  
\- R2/R3/R4-compliant uplift logic  
\#\#\# Before vs After  
\| Category \| Draft Diwali Units \| Corrected Diwali Units \| Draft Base Units \| Corrected Base Units \| Draft Uplift \| Corrected Uplift \|  
\|----------\|-----------:\|-----------:\|-----------:\|-----------:\|-----------:\|-----------:\|  
\| Beverages \| 3,415.0 \| 3,756.33 \| 3,036.0 \| 675.71 \| 1.12 \| 5.56 \|  
\| Diyas & Decor \| 1,905.0 \| 2,133.00 \| 1,280.0 \| 186.93 \| 1.49 \| 11.41 \|  
\| Dry Fruits \| 1,953.0 \| 1,953.00 \| 1,192.0 \| 235.91 \| 1.64 \| 8.28 \|  
\| Snacks \| 4,829.0 \| 5,285.00 \| 3,545.0 \| 737.44 \| 1.36 \| 7.17 \|  
\| Staples \| 4,112.0 \| 4,272.00 \| 4,034.0 \| 810.61 \| 1.02 \| 5.27 \|  
\| Sweets \| 2,362.0 \| 2,450.00 \| 1,600.0 \| 300.50 \| 1.48 \| 8.15 \|  
\---  
\#\# Summary  
The draft query should not be accepted because it:  
1\. Dropped valid sales records due to SKU formatting mismatches.  
2\. Included duplicate and erroneous sales transactions.  
3\. Used festive weeks in the baseline calculation.  
4\. Violated the R1 weekly demand definition.  
5\. Ignored SKU-level qualification and uplift rules (R2-R4).  
After applying the required data-quality fixes and business rules, uplift values increased significantly across all categories, indicating that the original query materially understated the Diwali demand impact.  
