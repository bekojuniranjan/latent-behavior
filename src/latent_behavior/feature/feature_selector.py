import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 

class FeatureSelector(BaseEstimator, TransformerMixin):
    def __init__(self, selected_features):
        super().__init__() 
        self.selected_features = selected_features

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        missing = set(self.selected_features) - set(X.columns)
        if missing:
            raise ValueError(f"Missing features: {missing}")
        return X.loc[:, self.selected_features].copy()