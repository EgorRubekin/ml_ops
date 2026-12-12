CREATE DATABASE IF NOT EXISTS transactions_db;
CREATE TABLE IF NOT EXISTS transactions_db.transactions (
    transaction_id String,
    transaction_time DateTime('UTC'),
    merch LowCardinality(String),
    cat_id LowCardinality(String),
    amount Float64 CODEC(ZSTD(1)),
    name_1 String,
    name_2 String,
    gender LowCardinality(String),
    us_state LowCardinality(String),
    lat Float64,
    lon Float64,
    merchant_lat Float64,
    merchant_lon Float64,
    target Nullable(UInt8)
) ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(transaction_time)
ORDER BY (us_state,transaction_id);
CREATE TABLE IF NOT EXISTS transactions_db.transactions_queue (
    transaction_id String,
    transaction_time String,
    merch String,
    cat_id String,
    amount Float64,
    name_1 String,
    name_2 String,
    gender String,
    us_state String,
    lat Float64,
    lon Float64,
    merchant_lat Float64,
    merchant_lon Float64,
    target Nullable(UInt8)
) ENGINE = Kafka SETTINGS
kafka_broker_list = 'redpanda:9092',
kafka_topic_list = 'transactions',
kafka_group_name = 'clickhouse-transactions',
kafka_format = 'JSONEachRow',
kafka_num_consumers = 1,
kafka_skip_broken_messages = 0;
CREATE MATERIALIZED VIEW IF NOT EXISTS transactions_db.consume_transactions
TO transactions_db.transactions AS
SELECT transaction_id,parseDateTimeBestEffort(transaction_time,'UTC') AS transaction_time,
       merch,cat_id,amount,name_1,name_2,gender,us_state,lat,lon,merchant_lat,merchant_lon,target
FROM transactions_db.transactions_queue;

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
