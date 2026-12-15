\# D1 & D3: Prompt Library

\#\# D1: Prompt for Part B Multiplier Step (R2, R3, R4)

\* \*\*Task:\*\* Write Python/SQL logic to compute R2 baseline (\`baseline\`), R3 festive ratio (\`weekly\_units / baseline\`), and R4 festive multipliers (\`festive\_multipliers(origin)\`) for each \`(category, festival\_label)\` pair using only data up to \`origin\` (\`week\_no \<= origin\`).  
\* \*\*Context:\*\*  
  \* Tables and columns with types:  
    \* \`weekly\_demand\`: \`sku\_id\` (TEXT), \`week\_no\` (INTEGER), \`week\_start\` (TEXT), \`is\_festive\_week\` (INTEGER: \`0\` \= non-festive, \`1\` \= festive), \`festival\_label\` (TEXT, empty/NULL when non-festive), \`weekly\_units\` (REAL), \`price\_inr\` (INTEGER).  
    \* \`sku\_master\`: \`sku\_id\` (TEXT), \`sku\_name\` (TEXT), \`category\` (TEXT), \`launch\_date\` (TEXT).  
    \* \`calendar\`: \`date\` (TEXT), \`week\_start\` (TEXT), \`week\_no\` (INTEGER), \`festival\_label\` (TEXT), \`is\_festive\_week\` (INTEGER).  
  \* Exact rules:  
    \* R1: \`weekly\_units \= 7 \* average of non-blank daily units\_sold in a week\`.  
    \* R2: For week \`W\` and a SKU, mean \`weekly\_units\` of non-festive weeks (\`is\_festive\_week \= 0\`) in \`\[W \- 12, W \- 1\]\`; SKU qualifies only if it has at least \`4\` such weeks (otherwise cold-start / excluded).  
    \* R3: For a festive week \`W\` of a qualifying SKU, \`weekly\_units\` of \`W\` divided by R2 baseline for \`W\`.  
    \* R4: For origin \`O\`, mean of R3 over all qualifying SKUs of \`category\` and all weeks with \`festival\_label\` and \`week\_no \<= O\` (nothing after \`O\`).  
\* \*\*Constraints:\*\*  
  \* Use only the columns listed above.  
  \* List assumptions instead of guessing.  
  \* Never filter non-festive weeks by \`festival\_label \= ''\` alone; use \`is\_festive\_week \= 0\` and handle blanks/NULLs safely.  
  \* Do not use any data with \`week\_no \> origin\`.  
\* \*\*Format:\*\* Provide clean, well-documented \`snake\_case\` functions, a brief bulleted list of explicit assumptions, and a concise verification check confirming no post-origin leakage.

\---

\#\# D3: Reusable Audit & Query Prompt Entry

\* \*\*Name:\*\* Festive Uplift & Historical SQL Audit Prompt  
\* \*\*Use When:\*\* Writing or auditing SQL/Python queries that compute festival-week demand uplift or historical comparisons from cleaned or raw sales tables.  
\* \*\*Inputs:\*\* \`{target\_week\_no}\`, \`{baseline\_start\_week}\`, \`{baseline\_end\_week}\`, \`{festival\_filter\_column}\`, \`{cleaned\_weekly\_table}\`, \`{raw\_sales\_table}\`, \`{sku\_master\_table}\`, \`{calendar\_table}\`  
\* \*\*Prompt:\*\*  
  \> Using \`{cleaned\_weekly\_table}\`, \`{sku\_master\_table}\`, and \`{calendar\_table}\`, compute demand for week \`{target\_week\_no}\` and baseline demand over non-festive weeks (\`{festival\_filter\_column} \= 0\`) between \`{baseline\_start\_week}\` and \`{baseline\_end\_week}\` by category. Use only the listed columns, state any assumptions explicitly instead of guessing, and do not reference \`{raw\_sales\_table}\` unless explicitly auditing raw-data defects.  
\* \*\*Check Before Sending:\*\*  
  \* Confirm \`sku\_id\` casing and whitespace are normalized before joining \`{raw\_sales\_table}\` to \`{sku\_master\_table}\` (prevents unmatched \`sku\_id\` rows from dropping on inner join).  
  \* Confirm exact duplicate rows are removed and \`units\_sold \> 1,000\` entry errors are blanked rather than summed raw or zero-filled.  
  \* Confirm baseline weeks exclude festive weeks using \`{festival\_filter\_column} \= 0\` rather than taking an unfiltered \`BETWEEN\` range.  
  \* Confirm weekly demand uses R1 (\`7.0 \* AVG(units\_sold)\`) rather than unadjusted raw \`SUM(units\_sold)\`.  
  \* Confirm R2 qualification (\`\>= 4\` non-festive weeks in \`\[W-12, W-1\]\`) and SKU-level R3/R4 ratios are used rather than unverified category aggregates when building R4 multipliers.  
\* \*\*Last Updated:\*\* 2026-12-15  
