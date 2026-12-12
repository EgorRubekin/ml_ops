SELECT us_state,
       tupleElement(winner,1) AS cat_id,
       tupleElement(winner,2) AS transaction_id,
       max_amount
FROM (
    SELECT us_state,
           argMax(tuple(toString(cat_id),transaction_id,amount),tuple(amount,transaction_id)) AS winner,
           max(amount) AS max_amount
    FROM transactions_db.transactions FINAL
    GROUP BY us_state
)
ORDER BY us_state
FORMAT CSVWithNames;
