# Customer Segmentation and Retention Analysis

**Live app:** https://customer-segmentation-edyycdcth94nsldf99fv3p.streamlit.app

Which customers matter most, who is slipping away, and whom to contact first.

**Tools:** Python, SQL (SQLite), scikit-learn, Power BI, Streamlit
**Data:** Online Retail II, UCI Machine Learning Repository

## Process
1. Cleaned 1,067,371 rows down to 776,577 (5,852 customers)
2. Built RFM scores and cohort retention in SQL
3. Segmented customers (RFM rules and K-Means)
4. Predicted 90-day churn (Random Forest)
5. Built a Power BI dashboard and a Streamlit app

## Key findings
- Champions generate about 69% of £17.1M revenue
- About 21% of new customers buy again the next month (Jan 2010 to Oct 2011 cohorts)
- Churn model: AUC 0.794, recall 80%, precision 75%

## Limitations
- Cancelled orders are removed, but their original purchases are not
- The churn test window is the pre-Christmas season
- December 2011 is a partial month
- Segmentation and churn scripts were run in Google Colab

## Dashboard
![Overview](screenshots/overview.png)
![Segments](screenshots/segment.png)
![Retention](screenshots/retention.png)
![Action list](screenshots/action.png)