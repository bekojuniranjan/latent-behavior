import os 
import argparse
import numpy as np
import pandas as pd

from sklearn.model_selection import GroupKFold

from src.latent_behavior.utils import get_param, save_param
from src.latent_behavior.factory import LatentBehaviorPrediction
from src.latent_behavior.logger import Logger
from src.latent_behavior.time_based_split import CategoryTimeSeriesSplit
from src.latent_behavior.metrics import overall_metrics, plot_confusion_matrix, tool_level_metrics, metrics_by_group, attack_level_metrics, attack_level_table, plot_attack_level_heatmap
from src.latent_behavior.utils import write_summary
from sklearn import set_config
set_config(transform_output="pandas")

logger = Logger(name="Latent Tool Behavior").get_logger()


if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser(
        prog="Latent Tool Behavior",
        description="This project identify the behavior of the latent tools",
        epilog="""
            Example Usage: python3 -m src.latent_behavior.main.cross_val --from_run_name test --model_type random_forest --split group_kfold
        """
    )

    arg_parser.add_argument(
        "--from_run_name",
        default="Latent_Behavior_experiment",
        type=str
    )

    arg_parser.add_argument(
        "--model_type",
        default="random_forest",
        type=str,
        choices=['random_forest', 'svc', 'xgboost']
    )

    arg_parser.add_argument(
        "--split",
        default="group_kfold",
        type=str,
        choices=['group_kfold','cat_timeseries']
    )

    args = arg_parser.parse_args() 

    exp_path = os.path.join('dump', args.from_run_name)
    # if not os.path.exists(exp_path):
    #     os.makedirs(exp_path, exist_ok=True)

    params = get_param()
    params['model_used'] = args.model_type
    params['split_technique'] = args.split

    save_param(params, os.path.join(exp_path, "params.yaml"))
    

    logger.info("Latent Tool Behavior Cross-validation")
    logger.info(f"Parameters: {params}")

    logger.info("Loading Features")
    X = pd.read_csv(os.path.join(exp_path, "X_data.csv"))
    y = np.load(os.path.join(exp_path, "y_data.npy"))

    logger.info("Initializing the Latent Behavior Model")
    factory = LatentBehaviorPrediction()
    factory.initialize_pipeline(
        fields_max_value=params.get('fields_max_value'),
        selected_features=params.get('features_list'),
        model_type=args.model_type,
        model_params=params['params'].get(args.model_type)
    )

    logger.info("Selecting Cross Validation Split Technique")
    if args.split == "group_kfold":
        cv = GroupKFold(n_splits=params['cross_val']['n_splits'])
        groups = X['run_id'] #.map(lambda x: x.split("_")[0])
    elif args.split == "cat_timeseries":
        cv = CategoryTimeSeriesSplit(**params['cross_val'])
        groups=None

    logger.info("Starting Cross Validation")
    eval_df = factory.cross_validate(
        X, 
        y, 
        cv=cv,
        groups=groups
    )
    eval_df.to_csv(os.path.join(exp_path, 'eval.csv'), index=False)

    # Calculate the metrics
    overall_metrics_value = overall_metrics(eval_df=eval_df)
    cm = plot_confusion_matrix(eval_df=eval_df)

    cm.figure_.savefig(
        os.path.join(exp_path, "confusion_matrix.png"), 
        dpi=300, 
        bbox_inches='tight'
    )

    tool_idx_2_name_mapping = eval_df[['tool', 'true']].astype(str).drop_duplicates().set_index('true').to_dict()['tool']
    tool_level_metrics = tool_level_metrics(eval_df=eval_df).rename(index=tool_idx_2_name_mapping)


    metrics_by_attack = metrics_by_group(eval_df, "attack")
    metrics_by_mode = metrics_by_group(eval_df, "mode")
    metrics_by_rate_pps = metrics_by_group(eval_df, "rate_pps")


    attack_level_table_value = attack_level_table(eval_df=eval_df).rename(index=tool_idx_2_name_mapping)

    attack_level_heat_map = plot_attack_level_heatmap(eval_df=eval_df)
    attack_level_heat_map.figure.savefig(
        os.path.join(exp_path, "attack_level_heat_map.png"), 
        bbox_inches="tight", 
        dpi=300
    )

    # Write the summary to the Markdown summary.md file
    write_summary(
        exp_path, 
        overall_metrics_value, 
        cm_path=os.path.join(exp_path, "confusion_matrix.png"),
        tool_level_metrics=tool_level_metrics,
        metrics_by_attack=metrics_by_attack,
        metrics_by_mode=metrics_by_mode,
        metrics_by_rate_pps=metrics_by_rate_pps,
        attack_level_table=attack_level_table_value,
        attack_level_heat_map_path=os.path.join(exp_path, "attack_level_heat_map.png")
    )



