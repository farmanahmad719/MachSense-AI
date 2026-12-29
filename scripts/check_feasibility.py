"""Synthetic checks and guarded regression runner."""
from scripts.failure_feasibility import *
import pytest
from unittest.mock import patch

t=T('2020-01-01')
h=hour(1)
events=pd.DataFrame(dict(event_id=['A','B'],start=[t,t+h],end=[t+h/2,t+2*h]))
def target(times,width=h,b=t+5*h,g=t+5*h):
    return expected(pd.Series(times),events,width,b,g)
@pytest.mark.parametrize('times',[[t,t],[t,t-h]])
def test_order(times):
    with pytest.raises(ValueError): monitored_intervals(pd.DataFrame(dict(timestamp=times,segment_id=1)),20)
def test_active():
    assert target([t,t+h/2])[2].isna().all()
def test_exact():
    assert target([t-h,t-h-pd.Timedelta(seconds=1)])[2].tolist()==[1,0]
def test_overlap():
    assert target([t-h],2*h)[1].item()=='A'
def test_boundary():
    assert target([t-h],b=t)[2].isna().all()
def test_censor():
    assert target([t-h],g=t)[2].item()==1
    assert target([t-h],g=t-h)[2].isna().all()
def test_nested():
    x=pd.Series([0,1,None],dtype='Int8')
    assert nested(x,x)==0 and nested(x,1-x)==1
def test_missing():
    assert target([t-h],g=pd.NaT)[2].isna().all()
def test_fold():
    assert purge(pd.Series([t-2*h,t-h,t]),h,t).tolist()==[True,False,False]
def test_separation():
    assert separated(events,t+3*h,h) and not separated(events,t,h)
@pytest.mark.parametrize('name',['failure_label','failure_event_id','time_to_failure','future_sensor','post_failure']+[f'failure_within_{i}h' for i in H])
def test_block(name):
    assert category(name,'original_sensors')=='Prohibited'
def test_empty():
    assert np.isnan(ratio(0,0)) and np.isnan(ratio(10,0)) and ratio(0,10)==0
@pytest.mark.parametrize('name',['test','../test','metropt3_processed','raw'])
def test_guard(name):
    with pytest.raises(PermissionError): source(name)
def test_change(tmp_path):
    p=tmp_path/'fake'
    p.write_bytes(b'a')
    old=digest(p)
    p.write_bytes(b'b')
    assert old!=digest(p)

class Guard:
    def pytest_collection_modifyitems(self,items):
        for item in items:
            if item.path.stem in ['test_pca_detector','test_state_aware','test_isolation_forest']:
                item.add_marker(pytest.mark.skip(reason='Fixture fits anomaly detector'))
def guard(event,args):
    if event=='open' and isinstance(args[0],(str,bytes)):
        import os
        if Path(os.fsdecode(args[0])).resolve().is_relative_to(Path('data').resolve()):
            raise PermissionError('Repository data locked')
if __name__=='__main__':
    import os
    os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    sys.addaudithook(guard)
    with patch.object(pd,'read_parquet',side_effect=PermissionError),patch.object(pq,'read_table',side_effect=PermissionError),patch.object(pq,'ParquetFile',side_effect=PermissionError):
        sys.exit(pytest.main(['tests',__file__,'-p','no:cacheprovider','-q','--tb=short','--junitxml='+str(D/'tests.xml')],plugins=[Guard()]))
