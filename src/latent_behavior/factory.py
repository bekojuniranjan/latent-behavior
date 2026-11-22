from typing import List, Tuple

import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC 


from src.latent_behavior.feature.field_feature import PacketLevelFieldFeature
from src.latent_behavior.feature.timing_feature import PacketLevelTimingFeatureExtractor
from src.latent_behavior.feature.feature_union import DataFrameFeatureUnion

class BaseFactory:
    def __init__(self):
        pass 

    def preprocessing(self, pcaps: List[str]=None):
        raise NotImplementedError

    def initialize_pipeline(self, steps: List[Tuple]=None):
        self.pipeline = Pipeline(steps=steps)

    def predict(self, X: pd.DataFrame, est=None, *args, **kwargs):
        if est is None: 
            if self.pipeline is None: 
                raise ValueError("Pipeline is not Created. First create the pipeline and train the model.")

            est = self.pipeline

        return est.predict(X, *args, **kwargs)


    def train(self, X: pd.DataFrame, y: pd.Series, *args, **kwargs):
        if self.pipeline is None:
            raise ValueError("Pipeline is not Created. First create the pipeline.")

        self.pipeline.fit(X, y, *args, **kwargs)

    def cross_validate(self, X: pd.DataFrame, y:pd.Series, *args, **kwargs):
        raise NotImplementedError


class LatentBehaviorPrediction(BaseFactory):
    def __init__(self):
        super().__init__()

        self.models = {
            'random_forest': RandomForestClassifier,
            'svc': SVC
        }

    def preprocessing(self, pcaps = None):
        self.feature_pipeline = Pipeline([
            (
                "features", DataFrameFeatureUnion(
                    transformer_list=[
                        ("packet_level", PacketLevelFieldFeature()), 
                        ("timing_level", PacketLevelTimingFeatureExtractor())
                    ],
                    on=['file_name', 'packet_id', 'tool'], how='inner'
                ),
            )
        ])
        return self.feature_pipeline.fit_transform(pcaps)



    def initialize_pipeline(
            self, 
            steps = None,
            cols_to_scale: List[str] | None = None, 
            model_type: str = 'random_forest',
            model_params: dict = None
        ):
        model = self.models.get(model_type, default=RandomForestClassifier)
        if steps is None: 
            steps = [
                
            ]
        return super().initialize_pipeline(steps)

    