"""Show what naive pandas parsing does. Usage: python -I 09_pandas_gotchas.py <mrf.csv>"""
import sys, time, resource, pandas as pd
src = sys.argv[1]
# 1. naive: treat row 1 as header
t = time.time()
df0 = pd.read_csv(src, nrows=3, low_memory=False)
print('naive header row -> columns:', len(df0.columns), 'unnamed:', sum(c.startswith('Unnamed') for c in df0.columns))
# 2. default type inference on code columns
df = pd.read_csv(src, skiprows=2, usecols=['code|1', 'code|3', 'code|4', 'code|4|type', 'standard_charge|gross'], low_memory=False)
print(df.dtypes.to_dict())
nd = df[df['code|4|type'] == 'NDC']['code|4']
print('NDC sample after default inference:', nd.head(3).tolist())
print('code|3 (RC) sample:', df['code|3'].dropna().head(3).tolist())
# 3. full read as strings: time + memory
t = time.time()
full = pd.read_csv(src, skiprows=2, dtype=str, keep_default_na=False, na_values=[''], low_memory=False)
print('full dtype=str read: %.1fs, shape %s, deep mem %.2f GB, peak RSS %.2f GB' % (
    time.time() - t, full.shape, full.memory_usage(deep=True).sum() / 1e9,
    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
