import os
from functools import reduce
import pandas as pd 
from sklearn.pipeline import FeatureUnion
from src.latent_behavior.feature.field_feature import PacketLevelFieldFeature
from src.latent_behavior.feature.timing_feature import PacketLevelTimingFeatureExtractor

class DataFrameFeatureUnion(FeatureUnion):
    def __init__(self, transformer_list, on, how,  *, n_jobs = None, transformer_weights = None, verbose = False):
        super().__init__(transformer_list, n_jobs=n_jobs, transformer_weights=transformer_weights, verbose=verbose)
        self.on = on
        self.how = how

    def _merge(self, dfs):
        return reduce(
            lambda left, right: pd.merge(
                left, right,
                on=self.on,
                how=self.how,
                validate="one_to_one"
            ),
            dfs
        )

    def fit_transform(self, X, y = None, **fit_params):
        dfs = [
            transformer.fit_transform(X)
            for name, transformer in self.transformer_list
        ]
        return self._merge(dfs)

    def transform(self, X):
        dfs = [
            transformer.transform(X)
            for name, transformer in self.transformer_list
        ]
        return self._merge(dfs)


if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    feature_union = DataFrameFeatureUnion([
        ("packet_level", PacketLevelFieldFeature()), 
        ("timing_level", PacketLevelTimingFeatureExtractor())
    ],on=['file_name', 'packet_id', 'tool'], how='inner')
    feature_union.fit_transform(pcaps_file)