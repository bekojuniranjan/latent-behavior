import os
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 
from scapy.all import PcapReader, TCP
from src.latent_behavior.feature.field_feature import PacketLevelFieldFeature
from sklearn.pipeline import Pipeline


from scipy.stats import kendalltau


def shannon_entropy(data):
    _, counts = np.unique(data, return_counts=True)

    probs = counts/counts.sum()
    return np.abs(-np.sum(probs * np.log2(probs)))

def kendall_monotonicity(x):
    """Kendall's tau for measuring monotonicity by comparing the ordering of all pairs of observation 

    tau = (Number of concordant pairs - Number of discordant pair) / C(n, 2)

    For eg: 1,3,2,4,5
    The concordant pairs are: (1,3), (1,2), (1,4), (1,5), (2,4), (2,5), (3,4), (3,5), (4, 5)
    Total concordant pairs is 9TC

    The discordant pairs are: (3, 2)
    Total discordant paris is: 1
    C(5, 2) = 10

    tau = (9-1)/10 = 0.8

    Parameters
    ----------
    x : list | np.ndarray | pd.Series
        list of numbers

    Returns
    -------
    float
        monotonicity number that range from -1 to +1
    """
    x = np.array(x)
    try:
        if np.all(x == x[0]):
            return 0
    except IndexError as e: 
        # Index error occurs when x is empty.
        return 0
    return kendalltau(np.arange(len(x)), x).statistic

def safe_mode(series, default=np.nan):
    modes = series.mode()
    return modes.iloc[0] if not modes.empty else default

def extract_timing_features(window):
    attack_window = window.loc[(window['packet_type']=='SYN') | (window['packet_type']=='UDP')]

    # Based on the requirement documents from Professor 
    # attacker window calculates the total number of packets sent in closed mode by Target node 
    # i.e. RST_ACK in TCP mode by target node and ICMP Unreachable in UDP mode by target node.
    target_reset_window = window.loc[(window['packet_type'].isin(['ICMP Unreachable', 'RST_ACK']))]

    # However, my assumption is: counting the number of packet the target node reset or rejects 
    # this does not capture the behavior of attacker node. 
    # To encode the behavior of attacker node, we need to check number of RST packet send by the attacker node
    # in responds to SYN ACK in open mode.

    gap_mean = attack_window['inter-arrival_time'].mean()
    gap_std = attack_window['inter-arrival_time'].std()
    ser =  pd.Series({
        'ttl': safe_mode(attack_window['ttl'], default=0),
        'pkt_len': attack_window['pkt_len'].mean(),
        

        "srcport_entropy":  shannon_entropy(attack_window['source_port']),
        "srcport_step_med": attack_window['source_port'].diff().abs().median(),
        "srcport_reuse": (1 - len(np.unique(attack_window['source_port'])) / len(attack_window)) if len(attack_window) else 0,   # 1 - unique_port_count / total number of packets 


        "ipid_entropy": shannon_entropy(attack_window['ip_id']),
        "ipid_monotonic": kendall_monotonicity(attack_window['ip_id']),

        "gap_mean_ms": gap_mean,
        "gap_std_ms": gap_std,
        "gap_fano": gap_std**2 / gap_mean if gap_mean > 0 else np.nan,
        "gap_burstiness": (gap_std - gap_mean) / (gap_std + gap_mean),
        "pps": len(attack_window),

        "kernel_rejects": len(target_reset_window),
        "refused_ratio": len(target_reset_window) / len(attack_window)  if len(attack_window) else 0,
        "fan_out": len(attack_window['dest'].unique()),   # for fan out, we just use the number of destination node, which is always 1 as per our phase 1 experiments.
                                                            # since, we have only 1 target node and 1 attacker node
    })
    return ser




class WindowFeatureExtraction(BaseEstimator, TransformerMixin):
    def __init__(self):
        super().__init__() 

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        df = X.copy()
        df = df.sort_values(['run_id', 'relative_time'])
        df['inter-arrival_time'] = df.groupby('run_id')['relative_time'].diff().fillna(0) * 1000
        df['relative_time'] = pd.to_datetime(df['relative_time'], unit='s')
        # rolling window slide by 1 sec at a time...
        data = df.groupby(['run_id', 
            pd.Grouper(key='relative_time', freq='1s')
        ], as_index=False).apply(extract_timing_features)
        data['window_id'] = data.groupby('run_id').cumcount()
        data['row_id'] = data['run_id'] + "_w" + data['window_id'].astype(str)
        data.drop(columns='window_id', inplace=True)
        
        # Use this code if you want rolling window slide by 1 packet 
        # rolling = df.groupby('run_id').rolling(window='1s', on='relative_time') #['inter-arrival_time'].apply(extract_timing_features)
        # for window in rolling:
        #     print(window)

        data = df[['run_id','tool', 'attack', 'mode','rate_pps','repeat']].drop_duplicates().merge(data, on='run_id', how='inner')

        return data
        
if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    field_feature_extractor = PacketLevelFieldFeature()
    print(pcaps_file[2:3])
    data = field_feature_extractor.fit_transform(pcaps_file[3:4])

    timing_feature_extractor = WindowFeatureExtraction()
    data = timing_feature_extractor.fit_transform(data)
    print(data)