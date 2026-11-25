import os 
import argparse
import numpy as np
import pandas as pd

from sklearn.model_selection import GroupKFold

from src.latent_behavior.utils import get_param, save_param
from src.latent_behavior.factory import LatentBehaviorPrediction
from src.latent_behavior.logger import Logger
from src.latent_behavior.time_based_split import CategoryTimeSeriesSplit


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

    arg_parser.add_argument(
        "--split",
        default="group_kfold",
        type=str,
        choices=['group_kfold','cat_timeseries']
    )

    args = arg_parser.parse_args() 

    exp_path = os.path.join('dump', args.run_name)
    if not os.path.exists(exp_path):
        os.makedirs(exp_path, exist_ok=True)

    params = get_param()
    params['model_used'] = args.model_type

    save_param(params, os.path.join(exp_path, "params.yaml"))
    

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

    X.to_csv(os.path.join(exp_path, "X_data.csv"), index=False)
    np.save(os.path.join(exp_path, "y_data.npy"), y)


    logger.info("Running Cross Validation")
    if args.split == "group_kfold":
        cv = GroupKFold(n_splits=params['cross_val']['n_splits'])
        groups = X['file_name'].map(lambda x: x.split("_")[0])
    elif args.split == "cat_timeseries":
        cv = CategoryTimeSeriesSplit(**params['cross_val'])
        groups=None

    eval_df = factory.cross_validate(
        X, 
        y, 
        cv=cv,
        groups=groups
    )
    eval_df.to_csv(os.path.join(exp_path, 'eval.csv'), index=False)

