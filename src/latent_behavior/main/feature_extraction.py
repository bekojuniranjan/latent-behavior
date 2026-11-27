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
            Example Usage: python3 -m src.latent_behavior.main.feature_extraction --run_name test
        """
    )

    arg_parser.add_argument(
        "--run_name",
        default="Latent_Behavior_experiment",
        type=str
    )

    args = arg_parser.parse_args() 

    exp_path = os.path.join('dump', args.run_name)
    if not os.path.exists(exp_path):
        os.makedirs(exp_path, exist_ok=True)

    logger.info("Latent Tool Behavior Cross-validation")
    pcaps_file_df = pd.read_csv("data/main_matrix.csv")

    logger.info("Initializing the Latent Behavior Model")
    factory = LatentBehaviorPrediction()

    logger.info("Preprocessing pcaps files for feature extraction")
    X, y = factory.preprocessing(pcaps_file_df=pcaps_file_df)

    X.to_csv(os.path.join(exp_path, "X_data.csv"), index=False)
    np.save(os.path.join(exp_path, "y_data.npy"), y)


