import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as ms
from statsmodels.stats.diagnostic import het_breuschpagan
from arch import arch_model

raw = yf.download("BTC-USD", start="2020-01-01")["Close"].squeeze()
returns = np.log(raw / raw.shift(1)).dropna()

returns = returns * 100

model = arch_model(returns, vol="GARCH", p=1, q=1)
result = model.fit()

cond_vol = result.conditional_volatility
cond_var = cond_vol ** 2

plt.figure(figsize=(12, 5))

cond_vol.plot() 

plt.title("BTC Conditional Volatility - GARCH(1,1)")
plt.ylabel("Conditional volatility (% per day)")
plt.xlabel("Date")
plt.savefig("reports/stage2_conditional_volatility.png", dpi=150)
plt.show()
plt.savefig("reports/stage2_conditional_volatility.png", dpi=150)
plt.show()

print(returns.head())
print(result.summary())