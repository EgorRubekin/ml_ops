import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import pytest
from app.features import features,pipeline
from tasks import training
from tasks.demo import create

@pytest.fixture
def dataset(tmp_path,monkeypatch):
    monkeypatch.setattr(training,'ROOT',tmp_path)
    create(tmp_path/'data/demo.csv')
    return tmp_path

def test_invalid_amount_is_rejected():
    row={'transaction_time':'2025-01-01','amount':-1,'us_state':'CA','cat_id':'online','merch':'a'}
    with pytest.raises(ValueError):features([row])

def test_temporal_window_and_publication(dataset):
    work=Path(training.prepare())
    context=json.loads((work/'context.json').read_text())
    assert context['window']==['2025-01','2025-02','2025-03']
    training.train(str(work));training.validate(str(work));training.publish(str(work))
    pointer=json.loads((dataset/'models/current.json').read_text())
    bundle=joblib.load(dataset/'models'/pointer['file'])
    assert bundle['last_month']=='2025-03'
    assert bundle['version']==pointer['version']
    next_context=json.loads((Path(training.prepare())/'context.json').read_text())
    assert next_context['window']==['2025-02','2025-03','2025-04']

def test_rejected_candidate_preserves_champion(dataset):
    work=Path(training.prepare());training.train(str(work));training.validate(str(work));training.publish(str(work))
    before=(dataset/'models/current.json').read_bytes()
    (work/'validation.json').write_text(json.dumps({'passed':False}))
    assert training.publish(str(work))=='rejected'
    assert (dataset/'models/current.json').read_bytes()==before

def test_month_append_is_idempotent(dataset):
    training.append_month('2025-07')
    first=pd.read_csv(training.source())
    training.append_month('2025-07')
    second=pd.read_csv(training.source())
    assert len(first)==len(second)
    assert not second.transaction_id.duplicated().any()
    assert pd.to_datetime(second.transaction_time,format='mixed',utc=True).dt.strftime('%Y-%m').max()=='2025-07'

def test_unlabeled_input_and_stable_identifier():
    from app.contract import normalize,COLUMNS
    row={'transaction_time':'2020-03-01 10:00','amount':'42','us_state':'CA','cat_id':'online','merch':'shop','unused':'value'}
    first=normalize(row)
    second=normalize(dict(reversed(list(row.items()))))
    assert first['target'] is None
    assert first['transaction_id']==second['transaction_id']
    assert set(first)==set(COLUMNS)

def test_existing_identifier_is_preserved():
    from app.contract import normalize
    result=normalize({'transaction_id':'known-id','transaction_time':'2020-03-01','amount':20,'target':'1'})
    assert result['transaction_id']=='known-id'
    assert result['target']==1
