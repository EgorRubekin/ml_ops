SELECT us_state,
       tupleElement(argMaxMerge(winner),1) AS cat_id,
       tupleElement(argMaxMerge(winner),2) AS transaction_id,
       maxMerge(max_amount) AS max_amount
FROM transactions_db.state_max
GROUP BY us_state
ORDER BY us_state
FORMAT CSVWithNames;
