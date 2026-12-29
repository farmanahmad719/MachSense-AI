"""Model-ready named projection. Extra fields never enter the score matrix."""
import pandas as pd
from pandas.api import types
from .isolation_forest import META

class SchemaError(ValueError):
    pass

def project(frame, names):
    if not isinstance(frame,pd.DataFrame) or frame.empty or not frame.columns.is_unique:
        raise SchemaError('Expected nonempty DataFrame with unique column names')
    cols = META + list(names)
    if not set(cols).issubset(frame.columns):
        raise SchemaError('Missing timestamp, segment or required feature')
    x = frame.loc[:,cols].reset_index(drop=True)
    if not types.is_datetime64_dtype(x.timestamp.dtype) or x.timestamp.isna().any():
        raise SchemaError('Use timezone-naive, nonmissing project timestamps')
    if not types.is_integer_dtype(x.segment_id) or x.segment_id.isna().any():
        raise SchemaError('Use nonmissing integer segments')
    for c in names:
        if not (types.is_integer_dtype(x[c]) or types.is_float_dtype(x[c])):
            raise SchemaError('Expected real numeric features')
    return x
