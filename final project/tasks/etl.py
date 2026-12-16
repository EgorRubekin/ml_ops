from app.common import db

def aggregate():
    with db() as con:
        con.execute("INSERT INTO daily_metrics(day,model_version,messages,spam_share,mean_score) SELECT created_at::date,model_version,count(*),avg(is_spam::float),avg(spam_probability) FROM predictions GROUP BY 1,2 ON CONFLICT(day,model_version) DO UPDATE SET messages=excluded.messages,spam_share=excluded.spam_share,mean_score=excluded.mean_score")
