\# Zippto Night Owl – Night Delivery Business Analysis



\## Project Overview

An end-to-end data analytics project investigating the business performance of Zippto's night-time food delivery operations (12 AM–4 AM IST). The analysis evaluates revenue, contribution margins, delivery performance, customer retention, refunds, and a free-delivery experiment.



\## Business Objectives

\- Compare day and night delivery performance.

\- Measure night-time contribution margin and profitability.

\- Identify city-level profitability challenges.

\- Analyze customer repeat behavior and refund rates.

\- Evaluate the observed impact of a free-delivery experiment.



\## Tools \& Technologies

\- Python

\- Pandas

\- SQL

\- Streamlit

\- Plotly

\- Git and GitHub



\## Key Findings

\- \*\*316,981\*\* delivered orders across the full 16-week period.

\- \*\*16.89%\*\* of delivered orders since launch occurred at night.

\- Night contribution margin: \*\*-₹24.36 per order\*\*.

\- Day contribution margin: \*\*₹94.88 per order\*\*.

\- Night repeat customer rate: \*\*85.72%\*\*.

\- Hyderabad had the weakest night contribution margin at \*\*-₹54.67 per order\*\*.

\- Night on-time delivery rate: \*\*80.31%\*\*, compared with 66.58% during the day.

\- The free-delivery experiment showed an observed \*\*14.85% lift\*\* in night orders per assigned user. This is an observed difference, not a confirmed statistically significant effect.



\## Dashboard

The interactive Streamlit dashboard presents:

\- Executive Overview

\- Day vs Night Performance

\- City Performance

\- Customer \& Experiment Analysis



\## Repository Structure

```text

Zippto\_Night\_Owl\_Analysis/

├── dashboard/

│   ├── app.py

│   └── data/

├── data/

│   ├── README.md

│   ├── questions.md

│   └── cost\_sheet.json

├── notebooks/

│   ├── 01\_data\_exploration.py

│   ├── 02\_data\_cleaning.py

│   └── 03\_business\_analysis.py

├── sql/

│   └── zippto\_analysis.sql

├── reports/

├── requirements.txt

└── README.md

```



\## How to Run Locally



1\. Clone this repository.

2\. Install dependencies:

&#x20;  `pip install -r requirements.txt`

3\. Run the dashboard:

&#x20;  `streamlit run dashboard/app.py`



The dashboard uses precomputed summary CSV files stored in `dashboard/data/`.



\## Data Availability

Raw and cleaned order-level datasets are excluded from this public repository. The analysis scripts are included for transparency, while the dashboard uses aggregated output files.



\## Business Recommendation

Night operations require a profitability-focused strategy. Review store operating costs, rider allocation, pricing, and city-level performance before expanding night delivery operations. Investigate Hyderabad first and validate experiment results statistically before scaling free delivery.



\---

\*\*Project:\*\* Zippto Night Owl Business Analysis  

\*\*Category:\*\* Data Analytics  

\*\*Dashboard:\*\* To be added after deployment  

\*\*Author:\*\* \[Balla Rakshitha]



