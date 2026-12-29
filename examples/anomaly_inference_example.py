"""Run python -m examples.anomaly_inference_example from the project root."""
import json
import pandas as pd
from src.anomaly_inference import AnomalyInferenceEngine
from src.anomaly_alerts import AlertStream

def demo():
    engine = AnomalyInferenceEngine.from_registry(model_id='Global')
    stream = AlertStream('Global','synthetic')
    # Deliberately extreme fixture. These are not physical measurements.
    readings = pd.DataFrame(1000.,columns=engine.features,index=range(6))
    readings['timestamp'] = pd.date_range('2000-01-01',periods=6,freq='10s')
    readings['segment_id'] = 1
    readings.loc[4,'TP2'] = float('nan')
    records = engine.score_batch(readings,explain=True)
    return [stream.update(row,'synthetic') for row in records]

if __name__ == '__main__':
    print(json.dumps(dict(source='synthetic',rows=demo()),indent=2,allow_nan=False))
