INSERT INTO transactions_db.state_max
SELECT us_state,
       argMaxState(tuple(toString(cat_id),transaction_id,amount),tuple(amount,transaction_id)),
       maxState(amount)
FROM transactions_db.transactions FINAL
GROUP BY us_state;
