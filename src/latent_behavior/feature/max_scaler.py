import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 

class MaxScaler(BaseEstimator, TransformerMixin):
    def __init__(self, fields_max_value):
        super().__init__() 
        self.fields_max_value = fields_max_value

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        df = X.copy()

        cols = list(self.fields_max_value.keys())
        df[cols] = df[cols].div(self.fields_max_value)

        return df
        
fields_max_value = {
    'source_port': 65535,
    'isn': 4_294_967_295,
    'ip_id': 65535,
    'ttl': 255,
    'tcp_window': 65535,
}
