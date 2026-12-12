CREATE TABLE IF NOT EXISTS scores (
    transaction_id text NOT NULL,
    model_version text NOT NULL,
    score double precision NOT NULL CHECK (score BETWEEN 0 AND 1),
    fraud_flag smallint NOT NULL CHECK (fraud_flag IN (0,1)),
    us_state text NOT NULL,
    merch text NOT NULL,
    cat_id text NOT NULL,
    amount double precision NOT NULL,
    transaction_time timestamptz NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (transaction_id,model_version)
);
CREATE INDEX IF NOT EXISTS scores_recorded_at ON scores(recorded_at DESC);
CREATE INDEX IF NOT EXISTS scores_state_merch ON scores(us_state,merch,recorded_at DESC);
