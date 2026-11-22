import os
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 
from scapy.all import PcapReader, IP, TCP

class PacketLevelFieldFeature(BaseEstimator, TransformerMixin):
    def __init__(self):
        super().__init__() 

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        self.file_name = []
        self.packet_ids = []
        self.source_port = []
        self.isn = []
        self.ipid = []
        self.ttl = []
        self.tcp_window = []
        self.tcp_options = []
        for path in X:
            with PcapReader(path) as packets: 
                for packet_id, packet in enumerate(packets):
                    if packet.haslayer(TCP) and "S" in packet[TCP].flags:
                        self.file_name.append(os.path.basename(path))
                        self.packet_ids.append(packet_id)
                        

                        self.source_port.append(packet[TCP].sport)
                        self.isn.append(packet[TCP].seq)

                        self.ipid.append(packet[IP].id)
                        self.ttl.append(packet[IP].ttl)
                        self.tcp_window.append(packet[TCP].window)
                        self.tcp_options.append(packet[TCP].options)

        df =  pd.DataFrame({
            'file_name': self.file_name,
            'packet_id': self.packet_ids,
            'source_port': self.source_port,
            'isn': self.isn,
            'ip_id': self.ipid,
            'ttl': self.ttl,
            'tcp_window': self.tcp_window,
            'tcp_options': self.tcp_options,
        })
        df['tool'] = df['file_name'].map(lambda x: x.split('.')[0].split("_")[1])
        return df

if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    field_feature_extractor = PacketLevelFieldFeature()
    data = field_feature_extractor.fit_transform(pcaps_file)
    data