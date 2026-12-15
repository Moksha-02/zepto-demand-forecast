\# AI Usage Log (E4)

\#\# Summary of AI Assistance  
\* \*\*Tasks Supported:\*\* Part D (\`ai/prompt\_library.md\`, \`ai/draft\_audit.md\`), \`README.md\` formatting and output consolidation (A3, B2–B3, C1–C3, E2, E3, E5), and Git / local repository setup steps.  
\* \*\*Verification & Ownership:\*\* Every script, SQL query, CSV output, table value, and Markdown line in this repository was reviewed, executed, and verified locally before committing. No unverified AI output was accepted.  
\* \*\*Formatting & Rules Check:\*\* All monetary figures use \`INR\` (no dollar signs), no external links or uploaded media files are included, and task labels (\`A1\`–\`A3\`, \`B2\`–\`B3\`, \`C1\`–\`C3\`, \`D1\`–\`D3\`, \`E1\`–\`E5\`) are marked consistently.

\#\# Detailed Log by Task  
\* \*\*A1–A3 (Data Cleaning & Quality Log):\*\* Used AI assistance to structure cleaning verification checks and the blank \`units\_sold\` assessment (\`NaN\` / \`NULL\` preserved rather than imputed as \`0\`); verified results directly from \`clean\_data.py\` and \`sql/01\_weekly\_demand.sql\`.  
\* \*\*B2–B3 (4-Week Forecast & Category Top-3):\*\* Verified \`outputs/forecast\_next4w.csv\` (\`120\` rows across weeks \`145\`–\`148\`, \`87,707.21\` units, \`INR 34,970,763.24\`) and \`outputs/top3\_by\_category.csv\` (\`sql/02\_rank\_forecast.sql\`), using AI to format summary tables cleanly.  
\* \*\*C1–C3 (Backtest & Forecast Band):\*\* Verified backtest metrics (\`8.81%\` model MAPE vs. \`16.22%\` baseline MAPE across \`360\` rows) and band bounds (\`0.8007\` to \`1.2377\`, \`96.67%\` inside band), using AI to organize explanations and check \`Assumption\` labeling.  
\* \*\*D1–D3 (AI Draft Audit & Prompt Library):\*\* Worked on the supplied AI draft and documented prompt/audit notes in \`ai/prompt\_library.md\` and \`ai/draft\_audit.md\`, reviewing every claim against project outputs.  
\* \*\*E1–E5 (Decision Memo, Model Card, Cold-Start Evaluation, AI Log & Run Order):\*\* Compiled \`docs/decision\_memo.md\`, \`README.md\` (\`E2\`, \`E3\`, \`E5\`), and \`AI\_LOG.md\`, verifying all pasted script outputs and cold-start metrics (\`SKU031\`–\`SKU033\`, \`INR 4,043,766.29\` total 4-week cold-start value).  
