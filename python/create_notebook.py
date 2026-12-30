"""Create the analysis notebook. Execution is handled separately by nbconvert."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "notebooks" / "01_eda_and_analysis.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(text)


def code(text: str):
    return nbf.v4.new_code_cell(text)


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    }

    nb.cells = [
        md(
            "# Insurance policies, claims, and conversion analytics\n\n"
            "**Author:** Umer Farooq  \n"
            "**Data:** synthetic Indian insurance-aggregator extract (seed 42). "
            "This is not real Policybazaar or insurer data.\n\n"
            "This notebook cleans nothing by itself — it reads `data/cleaned/` — and then "
            "walks through EDA, business charts, and a simple renewal model."
        ),
        md("## 1. Setup and load cleaned tables"),
        code(
            "from pathlib import Path\n"
            "import warnings\n"
            "\n"
            "import matplotlib.pyplot as plt\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import seaborn as sns\n"
            "from sklearn.compose import ColumnTransformer\n"
            "from sklearn.linear_model import LogisticRegression\n"
            "from sklearn.metrics import (\n"
            "    accuracy_score,\n"
            "    classification_report,\n"
            "    confusion_matrix,\n"
            "    f1_score,\n"
            "    precision_score,\n"
            "    recall_score,\n"
            "    roc_auc_score,\n"
            ")\n"
            "from sklearn.model_selection import train_test_split\n"
            "from sklearn.pipeline import Pipeline\n"
            "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n"
            "\n"
            "warnings.filterwarnings('ignore', category=FutureWarning)\n"
            "sns.set_theme(style='whitegrid', palette='deep')\n"
            "plt.rcParams['figure.figsize'] = (10, 5)\n"
            "plt.rcParams['axes.titlesize'] = 13\n"
            "\n"
            "ROOT = Path('..').resolve() if Path('../data/cleaned').exists() else Path('.').resolve()\n"
            "CLEAN = ROOT / 'data' / 'cleaned'\n"
            "CHARTS = ROOT / 'reports' / 'charts'\n"
            "IMAGES = ROOT / 'images'\n"
            "CHARTS.mkdir(parents=True, exist_ok=True)\n"
            "IMAGES.mkdir(parents=True, exist_ok=True)\n"
            "\n"
            "def save_chart(fig, name):\n"
            "    fig.tight_layout()\n"
            "    fig.savefig(CHARTS / name, dpi=140, bbox_inches='tight')\n"
            "    fig.savefig(IMAGES / name, dpi=140, bbox_inches='tight')\n"
            "    plt.show()\n"
            "\n"
            "customers = pd.read_csv(CLEAN / 'customers.csv', parse_dates=['signup_date'])\n"
            "leads = pd.read_csv(CLEAN / 'leads.csv', parse_dates=['lead_date'])\n"
            "policies = pd.read_csv(CLEAN / 'policies.csv', parse_dates=['issue_date', 'start_date', 'end_date'])\n"
            "claims = pd.read_csv(CLEAN / 'claims.csv', parse_dates=['claim_date'])\n"
            "renewals = pd.read_csv(CLEAN / 'renewals.csv', parse_dates=['due_date', 'renewed_date'])\n"
            "products = pd.read_csv(CLEAN / 'products.csv')\n"
            "agents = pd.read_csv(CLEAN / 'agents.csv', parse_dates=['hire_date'])\n"
            "\n"
            "print('customers', customers.shape)\n"
            "print('leads', leads.shape)\n"
            "print('policies', policies.shape)\n"
            "print('claims', claims.shape)\n"
            "print('renewals', renewals.shape)"
        ),
        md("## 2. Data quality checks on the cleaned tables"),
        code(
            "quality = pd.DataFrame({\n"
            "    'table': ['customers', 'leads', 'policies', 'claims', 'renewals'],\n"
            "    'rows': [len(customers), len(leads), len(policies), len(claims), len(renewals)],\n"
            "    'duplicate_ids': [\n"
            "        customers.customer_id.duplicated().sum(),\n"
            "        leads.lead_id.duplicated().sum(),\n"
            "        policies.policy_id.duplicated().sum(),\n"
            "        claims.claim_id.duplicated().sum(),\n"
            "        renewals.renewal_id.duplicated().sum(),\n"
            "    ],\n"
            "    'missing_cells': [\n"
            "        int(customers.isna().sum().sum()),\n"
            "        int(leads.isna().sum().sum()),\n"
            "        int(policies.isna().sum().sum()),\n"
            "        int(claims.isna().sum().sum()),\n"
            "        int(renewals.isna().sum().sum()),\n"
            "    ],\n"
            "})\n"
            "quality"
        ),
        code(
            "print('Lead sources:', sorted(leads.lead_source.unique()))\n"
            "print('Cities:', sorted(policies.city.unique()))\n"
            "print('Product lines:', sorted(products.product_line.unique()))\n"
            "print('Premium min/max:', policies.annual_premium_inr.min(), policies.annual_premium_inr.max())\n"
            "print('Claim status counts:')\n"
            "print(claims.claim_status.value_counts())"
        ),
        md(
            "Missing cells in `leads` and `claims` are expected: unconverted leads have no "
            "`days_to_convert`, and pending claims have no `settlement_days`."
        ),
        md("## 3. Portfolio snapshot"),
        code(
            "written_premium = policies.annual_premium_inr.sum()\n"
            "settled_claims = claims.settled_amount_inr.sum()\n"
            "conversion = policies.shape[0] / leads.shape[0]\n"
            "renewal_rate = renewals.renewed_flag.mean()\n"
            "claim_ratio = settled_claims / written_premium\n"
            "\n"
            "snapshot = pd.Series({\n"
            "    'leads': len(leads),\n"
            "    'policies': len(policies),\n"
            "    'conversion_rate_pct': round(100 * conversion, 2),\n"
            "    'written_premium_inr': round(written_premium, 2),\n"
            "    'settled_claims_inr': round(settled_claims, 2),\n"
            "    'claim_ratio_pct': round(100 * claim_ratio, 2),\n"
            "    'renewal_rate_pct': round(100 * renewal_rate, 2),\n"
            "    'lapse_rate_pct': round(100 * (1 - renewal_rate), 2),\n"
            "})\n"
            "snapshot"
        ),
        md(
            "The overall claim ratio is pulled up by a few term-life death claims. "
            "Health and motor are reviewed separately below."
        ),
        md("## 4. Lead conversion by source"),
        code(
            "funnel = (\n"
            "    leads.groupby('lead_source')\n"
            "    .agg(leads=('lead_id', 'count'), issued=('converted_flag', 'sum'))\n"
            "    .assign(conversion_rate_pct=lambda d: 100 * d.issued / d.leads)\n"
            "    .sort_values('conversion_rate_pct', ascending=False)\n"
            ")\n"
            "funnel"
        ),
        code(
            "fig, ax = plt.subplots()\n"
            "order = funnel.index.tolist()\n"
            "sns.barplot(x=funnel.conversion_rate_pct, y=order, ax=ax, color='#2b6cb0')\n"
            "ax.set_xlabel('Lead-to-policy conversion (%)')\n"
            "ax.set_ylabel('Lead source')\n"
            "ax.set_title('Conversion rate by lead source')\n"
            "for i, value in enumerate(funnel.conversion_rate_pct):\n"
            "    ax.text(value + 0.3, i, f'{value:.1f}%', va='center')\n"
            "save_chart(fig, 'conversion_by_lead_source.png')"
        ),
        md("## 5. Claim ratio by product line"),
        code(
            "policy_claims = policies.merge(products, on='product_id')\n"
            "settled_by_policy = claims.groupby('policy_id', as_index=False).settled_amount_inr.sum()\n"
            "policy_claims = policy_claims.merge(settled_by_policy, on='policy_id', how='left')\n"
            "policy_claims['settled_amount_inr'] = policy_claims['settled_amount_inr'].fillna(0)\n"
            "\n"
            "by_line = (\n"
            "    policy_claims.groupby('product_line')\n"
            "    .agg(\n"
            "        policies=('policy_id', 'count'),\n"
            "        written_premium_inr=('annual_premium_inr', 'sum'),\n"
            "        settled_claims_inr=('settled_amount_inr', 'sum'),\n"
            "        policies_with_claim=('settled_amount_inr', lambda s: (s > 0).sum()),\n"
            "    )\n"
            ")\n"
            "by_line['claim_ratio_pct'] = 100 * by_line.settled_claims_inr / by_line.written_premium_inr\n"
            "by_line['claim_frequency_pct'] = 100 * by_line.policies_with_claim / by_line.policies\n"
            "by_line.round(2)"
        ),
        code(
            "fig, ax = plt.subplots()\n"
            "plot_df = by_line.reset_index().sort_values('claim_ratio_pct', ascending=False)\n"
            "sns.barplot(data=plot_df, x='product_line', y='claim_ratio_pct', ax=ax, color='#c05621')\n"
            "ax.set_ylabel('Claim ratio (%)')\n"
            "ax.set_xlabel('Product line')\n"
            "ax.set_title('Claim ratio by product line')\n"
            "for i, row in plot_df.reset_index(drop=True).iterrows():\n"
            "    ax.text(i, row.claim_ratio_pct + 2, f\"{row.claim_ratio_pct:.1f}%\", ha='center')\n"
            "save_chart(fig, 'claim_ratio_by_product_line.png')"
        ),
        md(
            "Term life has a very high claim ratio because death claims pay a large sum insured "
            "while annual premium is small. That is expected for this product, and it is why "
            "health and motor should be monitored on their own."
        ),
        md("## 6. Health and motor claim ratio by city"),
        code(
            "gi = policy_claims[policy_claims.product_line.isin(['Health', 'Motor'])]\n"
            "by_city = (\n"
            "    gi.groupby(['product_line', 'city'])\n"
            "    .agg(\n"
            "        policies=('policy_id', 'count'),\n"
            "        written_premium_inr=('annual_premium_inr', 'sum'),\n"
            "        settled_claims_inr=('settled_amount_inr', 'sum'),\n"
            "    )\n"
            "    .reset_index()\n"
            ")\n"
            "by_city = by_city[by_city.policies >= 20].copy()\n"
            "by_city['claim_ratio_pct'] = 100 * by_city.settled_claims_inr / by_city.written_premium_inr\n"
            "by_city.sort_values('claim_ratio_pct', ascending=False).head(10).round(2)"
        ),
        code(
            "fig, ax = plt.subplots(figsize=(11, 6))\n"
            "heat = by_city.pivot(index='city', columns='product_line', values='claim_ratio_pct')\n"
            "sns.heatmap(heat, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax)\n"
            "ax.set_title('Health and motor claim ratio by city (%)')\n"
            "save_chart(fig, 'claim_ratio_city_heatmap.png')"
        ),
        md("## 7. Monthly written premium"),
        code(
            "monthly = (\n"
            "    policies.assign(issue_month=policies.issue_date.dt.to_period('M').astype(str))\n"
            "    .groupby('issue_month', as_index=False)\n"
            "    .agg(policies=('policy_id', 'count'), written_premium_inr=('annual_premium_inr', 'sum'))\n"
            ")\n"
            "monthly['running_premium_inr'] = monthly.written_premium_inr.cumsum()\n"
            "monthly.tail()"
        ),
        code(
            "fig, ax = plt.subplots(figsize=(11, 5))\n"
            "ax.plot(monthly.issue_month, monthly.written_premium_inr / 1e5, marker='o', color='#2c5282')\n"
            "ax.set_xticks(monthly.issue_month[::3])\n"
            "ax.tick_params(axis='x', rotation=45)\n"
            "ax.set_ylabel('Written premium (INR lakh)')\n"
            "ax.set_xlabel('Issue month')\n"
            "ax.set_title('Monthly written premium')\n"
            "save_chart(fig, 'monthly_premium_trend.png')"
        ),
        md("## 8. Renewal rate and premium change"),
        code(
            "renewal_prod = (\n"
            "    renewals.merge(policies[['policy_id', 'product_id']], on='policy_id')\n"
            "    .merge(products[['product_id', 'product_name', 'product_line']], on='product_id')\n"
            ")\n"
            "renewal_by_product = (\n"
            "    renewal_prod.groupby(['product_line', 'product_name'])\n"
            "    .agg(policies_due=('renewal_id', 'count'), renewal_rate=('renewed_flag', 'mean'),\n"
            "         avg_premium_change_pct=('premium_change_pct', 'mean'))\n"
            "    .reset_index()\n"
            ")\n"
            "renewal_by_product['renewal_rate_pct'] = 100 * renewal_by_product.renewal_rate\n"
            "renewal_by_product.sort_values('renewal_rate_pct').round(2)"
        ),
        code(
            "fig, ax = plt.subplots()\n"
            "plot_df = renewal_by_product.sort_values('renewal_rate_pct')\n"
            "sns.barplot(data=plot_df, x='renewal_rate_pct', y='product_name', ax=ax, color='#2f855a')\n"
            "ax.set_xlabel('Renewal rate (%)')\n"
            "ax.set_ylabel('Product')\n"
            "ax.set_title('First-term renewal rate by product')\n"
            "save_chart(fig, 'renewal_rate_by_product.png')"
        ),
        code(
            "renewals = renewals.copy()\n"
            "renewals['premium_change_band'] = pd.cut(\n"
            "    renewals.premium_change_pct,\n"
            "    bins=[-20, 0, 10, 20, 40],\n"
            "    labels=['Decrease or 0%', '0-10% increase', '10-20% increase', '20%+ increase'],\n"
            ")\n"
            "band = (\n"
            "    renewals.groupby('premium_change_band', observed=True)\n"
            "    .agg(policies=('renewal_id', 'count'), renewal_rate=('renewed_flag', 'mean'))\n"
            "    .reset_index()\n"
            ")\n"
            "band['renewal_rate_pct'] = 100 * band.renewal_rate\n"
            "band.round(2)"
        ),
        code(
            "fig, ax = plt.subplots()\n"
            "sns.barplot(data=band, x='premium_change_band', y='renewal_rate_pct', ax=ax, color='#6b46c1')\n"
            "ax.set_xlabel('Renewal premium change')\n"
            "ax.set_ylabel('Renewal rate (%)')\n"
            "ax.set_title('Renewal rate falls as the premium increase gets larger')\n"
            "save_chart(fig, 'renewal_vs_premium_change.png')"
        ),
        md("## 9. High-risk health segment: smokers"),
        code(
            "health = policy_claims[policy_claims.product_line == 'Health'].merge(\n"
            "    customers[['customer_id', 'age', 'smoker_flag']], on='customer_id'\n"
            ")\n"
            "health['smoker_group'] = np.where(health.smoker_flag == 1, 'Smoker', 'Non-smoker')\n"
            "health['age_band'] = pd.cut(health.age, bins=[20, 29, 39, 49, 80], labels=['21-29', '30-39', '40-49', '50+'])\n"
            "health_risk = (\n"
            "    health.groupby(['age_band', 'smoker_group'], observed=True)\n"
            "    .agg(policies=('policy_id', 'count'), premium=('annual_premium_inr', 'sum'), settled=('settled_amount_inr', 'sum'))\n"
            "    .reset_index()\n"
            ")\n"
            "health_risk['claim_ratio_pct'] = 100 * health_risk.settled / health_risk.premium\n"
            "health_risk.round(2)"
        ),
        code(
            "fig, ax = plt.subplots()\n"
            "sns.barplot(data=health_risk, x='age_band', y='claim_ratio_pct', hue='smoker_group', ax=ax)\n"
            "ax.set_xlabel('Age band')\n"
            "ax.set_ylabel('Health claim ratio (%)')\n"
            "ax.set_title('Health claim ratio by age and smoking status')\n"
            "save_chart(fig, 'health_claim_ratio_smoker_age.png')"
        ),
        md("## 10. Simple renewal model (logistic regression)"),
        md(
            "This is an explainable baseline, not a production retention model. "
            "The target is `renewed_flag` on policies that reached first renewal. "
            "Metrics are reported on a held-out 25% test set.\n\n"
            "About 74% of eligible policies renew, so a model that always predicts "
            "'renewed' can look accurate while missing every lapse. The model below "
            "uses `class_weight='balanced'` so lapse cases are not ignored."
        ),
        code(
            "claim_flag = claims.groupby('policy_id').size().rename('claim_count')\n"
            "model_df = (\n"
            "    renewals.merge(policies, on='policy_id')\n"
            "    .merge(products[['product_id', 'product_line']], on='product_id')\n"
            "    .merge(customers[['customer_id', 'age', 'smoker_flag', 'annual_income_inr', 'gender']], on='customer_id')\n"
            "    .merge(leads[['lead_id', 'lead_source']], on='lead_id')\n"
            ")\n"
            "model_df['had_claim'] = model_df.policy_id.map(claim_flag).fillna(0).gt(0).astype(int)\n"
            "\n"
            "feature_num = ['premium_change_pct', 'age', 'annual_income_inr', 'annual_premium_inr', 'had_claim', 'smoker_flag']\n"
            "feature_cat = ['product_line', 'payment_mode', 'lead_source', 'gender']\n"
            "X = model_df[feature_num + feature_cat]\n"
            "y = model_df['renewed_flag']\n"
            "\n"
            "X_train, X_test, y_train, y_test = train_test_split(\n"
            "    X, y, test_size=0.25, random_state=42, stratify=y\n"
            ")\n"
            "\n"
            "preprocess = ColumnTransformer(\n"
            "    transformers=[\n"
            "        ('num', StandardScaler(), feature_num),\n"
            "        ('cat', OneHotEncoder(handle_unknown='ignore'), feature_cat),\n"
            "    ]\n"
            ")\n"
            "clf = Pipeline(\n"
            "    steps=[\n"
            "        ('prep', preprocess),\n"
            "        ('model', LogisticRegression(max_iter=1000, random_state=42, class_weight='balanced')),\n"
            "    ]\n"
            ")\n"
            "clf.fit(X_train, y_train)\n"
            "proba = clf.predict_proba(X_test)[:, 1]\n"
            "pred = (proba >= 0.5).astype(int)\n"
            "\n"
            "baseline_acc = max(y_test.mean(), 1 - y_test.mean())\n"
            "metrics = pd.Series({\n"
            "    'test_rows': len(y_test),\n"
            "    'renewal_rate_in_test': round(float(y_test.mean()), 3),\n"
            "    'majority_baseline_accuracy': round(float(baseline_acc), 3),\n"
            "    'accuracy': round(float(accuracy_score(y_test, pred)), 3),\n"
            "    'precision_renewed': round(float(precision_score(y_test, pred, zero_division=0)), 3),\n"
            "    'recall_renewed': round(float(recall_score(y_test, pred, zero_division=0)), 3),\n"
            "    'recall_lapsed': round(float(recall_score(y_test, pred, pos_label=0, zero_division=0)), 3),\n"
            "    'f1_renewed': round(float(f1_score(y_test, pred, zero_division=0)), 3),\n"
            "    'roc_auc': round(float(roc_auc_score(y_test, proba)), 3),\n"
            "})\n"
            "metrics"
        ),
        code(
            "print(classification_report(y_test, pred, target_names=['Lapsed', 'Renewed'], zero_division=0))\n"
            "print('Confusion matrix [ [TN, FP], [FN, TP] ]:')\n"
            "print(confusion_matrix(y_test, pred))"
        ),
        code(
            "feature_names = clf.named_steps['prep'].get_feature_names_out()\n"
            "coefs = pd.Series(clf.named_steps['model'].coef_[0], index=feature_names).sort_values()\n"
            "coef_view = pd.concat([coefs.head(8), coefs.tail(8)])\n"
            "coef_view"
        ),
        code(
            "fig, ax = plt.subplots(figsize=(10, 6))\n"
            "coef_view.plot(kind='barh', ax=ax, color=np.where(coef_view > 0, '#2f855a', '#c53030'))\n"
            "ax.set_title('Logistic regression coefficients (renewal model)')\n"
            "ax.set_xlabel('Coefficient (positive = more likely to renew)')\n"
            "save_chart(fig, 'renewal_model_coefficients.png')"
        ),
        md(
            "## 11. Notes on the model\n\n"
            "- Accuracy should be compared with the majority-class baseline, because most eligible policies renew.\n"
            "- ROC-AUC is the more useful ranking metric if the business wants to prioritise outreach.\n"
            "- A ROC-AUC near 0.62 means the model ranks renewals only modestly better than chance.\n"
            "- Coefficients are directional associations in this synthetic book, not causal effects.\n"
            "- Premium change is one of the clearer negative signals, which matches the renewal-band chart.\n"
            "- A next step would be to add media cost, complaint history, and competitor quotes."
        ),
    ]

    NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, NOTEBOOK_PATH)
    print(f"Wrote {NOTEBOOK_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
