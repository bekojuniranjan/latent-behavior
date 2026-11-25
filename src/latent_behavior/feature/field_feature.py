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

        # features straight from header
        self.ttl = []
        self.pkt_len = []

        # random fields features (Needs Further Processing in next steps)
        self.source_port = []
        self.ipid = []

        # Timing Features
        self.time = []

        for path in X:
            with PcapReader(path) as packets: 
                initial_time = None
                for packet_id, packet in enumerate(packets):
                    if packet.haslayer(TCP) and "S" in packet[TCP].flags:
                        self.file_name.append(os.path.basename(path))
                        self.packet_ids.append(packet_id)

                        self.ttl.append(packet[IP].ttl)
                        self.pkt_len.append(packet[IP].len)
                        
                        self.source_port.append(packet[TCP].sport)
                        self.ipid.append(packet[IP].id)
                        
                        if initial_time is None: 
                            initial_time = packet.time
                        self.time.append(float(packet.time - initial_time))

        df =  pd.DataFrame({
            'file_name': self.file_name,
            'packet_id': self.packet_ids,
            'relative_time': self.time,

            'ttl': self.ttl,
            'pkt_len': self.pkt_len,
            
            'source_port': self.source_port,
            'ip_id': self.ipid,

        })

        df['tool'] = df['file_name'].map(lambda x: x.split('.')[0].split("_")[1])
        return df

if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    print(pcaps_file)
    field_feature_extractor = PacketLevelFieldFeature()
    data = field_feature_extractor.fit_transform(pcaps_file[5:6])
    print(data)