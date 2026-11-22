import os 
import argparse
import pandas as pd

from src.latent_behavior.utils import get_param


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
    print(params)

