import os 
import argparse
import pandas as pd

from src.latent_behavior.utils import get_param
from src.latent_behavior.factory import LatentBehaviorPrediction
from src.latent_behavior.logger import Logger
from sklearn import set_config
set_config(transform_output="pandas")

logger = Logger(name="Latent Tool Behavior").get_logger()


if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser(
        prog="Latent Tool Behavior",
        description="This project identify the behavior of the latent tools",
        epilog="""
            Example Usage: python3 -m src.latent_behavior.main.cross_val
        """
    )

    arg_parser.add_argument(
        "--run_name",
        default="Latent_Behavior_experiment",
        type=str
    )

    arg_parser.add_argument(
        "--model_type",
        default="random_forest",
        type=str,
        choices=['random_forest', 'svc']
    )

    args = arg_parser.parse_args() 

    
    params = get_param()

    logger.info("Latent Tool Behavior Cross-validation")
    logger.info(f"Parameters: {params}")
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]

    logger.info("Initializing the Latent Behavior Model")
    factory = LatentBehaviorPrediction()
    factory.initialize_pipeline(
        fields_max_value=params.get('fields_max_value'),
        selected_features=params.get('features_list'),
        model_type=args.model_type,
        model_params=params['params'].get(args.model_type)
    )

    logger.info("Preprocessing pcaps files for feature extraction")
    X, y = factory.preprocessing(pcaps=pcaps_file)


    logger.info("Running Cross Validation")
    results = factory.cross_validate(X, y)
