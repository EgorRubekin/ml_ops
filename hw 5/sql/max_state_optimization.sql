CREATE TABLE IF NOT EXISTS transactions_db.state_max (
    us_state LowCardinality(String),
    winner AggregateFunction(argMax,Tuple(String,String,Float64),Tuple(Float64,String)),
    max_amount AggregateFunction(max,Float64)
) ENGINE = AggregatingMergeTree ORDER BY us_state;
CREATE MATERIALIZED VIEW IF NOT EXISTS transactions_db.update_state_max
TO transactions_db.state_max AS
SELECT us_state,
       argMaxState(tuple(toString(cat_id),transaction_id,amount),tuple(amount,transaction_id)) AS winner,
       maxState(amount) AS max_amount
FROM transactions_db.transactions
GROUP BY us_state;
