from pathlib import Path
import numpy as np
import pandas as pd

def create(path="/project/data/demo.csv"):
    rng = np.random.default_rng(42)
    n = 12000
    time = pd.date_range("2025-01-01", "2025-06-30 23:59", periods=n)
    amount = rng.lognormal(3.5, 1.1, n)
    state = rng.choice(["CA","TX","NY","FL"],n)
    cat = rng.choice(["grocery","online","travel"],n)
    probability = 1/(1+np.exp(-(-6 + 1.8*np.log1p(amount/50) + (cat=="online")*.8)))
    df = pd.DataFrame({"transaction_id":[f"demo-{i}" for i in range(n)], "transaction_time":time.strftime("%Y-%m-%d %H:%M:%S"),"amount":amount,"us_state":state,"cat_id":cat,"merch":rng.choice(["shop_a","shop_b","shop_c"],n),"name_1":rng.choice(["Alex","Sam","Lee"],n),"name_2":rng.choice(["Miller","Smith"],n),"gender":rng.choice(["M","F"],n),"lat":rng.uniform(25,49,n),"lon":rng.uniform(-125,-67,n),"merchant_lat":rng.uniform(25,49,n),"merchant_lon":rng.uniform(-125,-67,n),"target":rng.binomial(1,probability)})
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(path,index=False)
    return df

if __name__ == "__main__":
    import sys
    create(sys.argv[1] if len(sys.argv)>1 else "/project/data/demo.csv")
