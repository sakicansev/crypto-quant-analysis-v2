import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan

raw = yf.download(["BTC-USD", "ETH-USD"], start ="2020-01-01")["Close"]

returns = np.log(raw / raw.shift(1)).dropna()

X = returns["BTC-USD"]
y = returns["ETH-USD"]
X = sm.add_constant(X)
model = sm.OLS(y, X).fit()

bp_test = het_breuschpagan(model.resid, model.model.exog)

plt.figure(figsize=(12, 5))
plt.plot(returns.index, model.resid, color='steelblue', linewidth=0.7)
plt.axhline(y=0, color='red', linewidth=1, linestyle='--')
plt.title('OLS Residuals Over Time - BTC/ETH')
plt.xlabel('Date')
plt.ylabel('Residual')
plt.tight_layout()
plt.savefig('reports/stage1_residuals.png')
plt.show()

print(model.summary())
print(returns.head())
print(raw.head())
print("Lagrange multiplier statistic:", bp_test[0])
print("p-value:", bp_test[1])
print("Chart saved.")