from typing import List, Tuple, Dict

import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC 
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.compose import ColumnTransformer

from src.latent_behavior.feature.field_feature import PacketLevelFieldFeature
from src.latent_behavior.feature.timing_feature import PacketLevelTimingFeatureExtractor
from src.latent_behavior.feature.feature_union import DataFrameFeatureUnion
from src.latent_behavior.feature.max_scaler import MaxScaler
from src.latent_behavior.feature.feature_selector import FeatureSelector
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
        self.label_encoder = LabelEncoder()

    def preprocessing(self, pcaps = None, target='tool'):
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
        df = self.feature_pipeline.fit_transform(pcaps)
        X = df.drop(columns=[target])
        y = df[target].copy()

        y = self.label_encoder.fit_transform(y)
        return X, y


    def initialize_pipeline(
            self, 
            steps = None,
            fields_max_value: Dict = None, 
            selected_features: List[str] = None,
            model_type: str = 'random_forest',
            model_params: dict = None
        ):
        model = self.models.get(model_type, RandomForestClassifier)
        if steps is None: 
            steps = [
                (
                    'column_transformer', ColumnTransformer([
                        ('max_scaler', MaxScaler(fields_max_value=fields_max_value), list(fields_max_value.keys())),
                    ], remainder='passthrough', verbose_feature_names_out=False)
                ),
                ('feature_selector', FeatureSelector(selected_features=selected_features)),
                ('model', model(**model_params))
            ]
        return super().initialize_pipeline(steps)

    def cross_validate(self, X, y, *args, **kwargs):
        self.pipeline.fit(X, y)
        self.pipeline.predict(X)