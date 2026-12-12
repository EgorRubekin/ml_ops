CREATE TABLE IF NOT EXISTS transactions_db.transactions_baseline
AS transactions_db.transactions
ENGINE = MergeTree ORDER BY tuple();
INSERT INTO transactions_db.transactions_baseline
SELECT * FROM transactions_db.transactions FINAL;
