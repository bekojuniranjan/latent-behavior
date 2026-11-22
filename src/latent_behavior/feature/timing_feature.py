import os
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 
from scapy.all import PcapReader, TCP

class PacketLevelTimingFeatureExtractor(BaseEstimator, TransformerMixin):
    def __init__(self):
        super().__init__() 

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        self.file_name = []
        self.packet_ids = []
        self.time = []
        self.interval_time = []
        for path in X:
            with PcapReader(path) as packets: 
                initial_time = None
                for packet_id, packet in enumerate(packets):
                    if packet.haslayer(TCP) and "S" in packet[TCP].flags:
                        self.file_name.append(os.path.basename(path))
                        self.packet_ids.append(packet_id)
                        
                        if initial_time is None: 
                            initial_time = packet.time
                        self.time.append(packet.time - initial_time)

        df =  pd.DataFrame({
            'file_name': self.file_name,
            'packet_id': self.packet_ids,
            'relative_time': self.time,
            # 'inter-arrival_time': self.interval_time
        })
        df['tool'] = df['file_name'].map(lambda x: x.split('.')[0].split("_")[1])
        df['inter-arrival_time'] = df.groupby('file_name')['relative_time'].diff().fillna(0)
        return df
        
if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    timing_feature_extractor = PacketLevelTimingFeatureExtractor()
    data = timing_feature_extractor.fit_transform(pcaps_file)
    print(data)