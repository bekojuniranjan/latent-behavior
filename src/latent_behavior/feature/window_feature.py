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
    Total concordant pairs is 9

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
    if np.all(x == x[0]):
        return 0
    return kendalltau(np.arange(len(x)), x).statistic


def extract_timing_features(window):
    window['ttl'].mode()

    gap_mean = window['inter-arrival_time'].mean()
    gap_std = window['inter-arrival_time'].std()
    ser =  pd.Series({
        'ttl': window['ttl'].mean(),
        'pkt_len': window['pkt_len'].mean(),
        

        "srcport_entropy":  shannon_entropy(window['source_port']),
        "srcport_step_med": window['source_port'].diff().abs().median(),
        "srcport_reuse": 1 - len(np.unique(window['source_port'])) / len(window),   # 1 - unique_port_count / total number of packets 


        "ipid_entropy": shannon_entropy(window['ip_id']),
        "ipid_monotonic": kendall_monotonicity(window['ip_id']),

        "gap_mean_ms": gap_mean,
        "gap_std_ms": gap_std,
        "gap_fano": gap_std**2 / gap_mean if gap_mean > 0 else np.nan,
        "gap_burstiness": (gap_std - gap_mean) / (gap_std + gap_mean),
        "pps": len(window),
    })
    return ser




class WindowFeatureExtraction(BaseEstimator, TransformerMixin):
    def __init__(self):
        super().__init__() 

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        df = X.copy()
        df = df.sort_values(['file_name', 'relative_time'])
        df['inter-arrival_time'] = df.groupby('file_name')['relative_time'].diff().fillna(0) * 1000
        df['relative_time'] = pd.to_datetime(df['relative_time'], unit='s')
        # rolling window slide by 1 sec at a time...
        
        data = df.groupby(['file_name', 'tool', 
            pd.Grouper(key='relative_time', freq='1s')
        ], as_index=False).apply(extract_timing_features)
        
        # Use this code if you want rolling window slide by 1 packet 
        # rolling = df.groupby('file_name').rolling(window='1s', on='relative_time') #['inter-arrival_time'].apply(extract_timing_features)
        # for window in rolling:
        #     print(window)

        return data
        
if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    field_feature_extractor = PacketLevelFieldFeature()
    print(pcaps_file[2:3])
    data = field_feature_extractor.fit_transform(pcaps_file[3:4])

    timing_feature_extractor = WindowFeatureExtraction()
    data = timing_feature_extractor.fit_transform(data)
    print(data)