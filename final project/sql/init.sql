CREATE TABLE predictions (
    request_id text PRIMARY KEY,
    message text NOT NULL,
    spam_probability double precision NOT NULL CHECK(spam_probability BETWEEN 0 AND 1),
    is_spam smallint NOT NULL CHECK(is_spam IN (0,1)),
    model_version text NOT NULL,
    source text NOT NULL,
    true_label smallint CHECK(true_label IN (0,1)),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON predictions(created_at DESC);
CREATE TABLE daily_metrics (
    day date NOT NULL,
    model_version text NOT NULL,
    messages bigint NOT NULL,
    spam_share double precision NOT NULL,
    mean_score double precision NOT NULL,
    PRIMARY KEY(day,model_version)
);
