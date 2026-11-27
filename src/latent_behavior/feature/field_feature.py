import os
from tqdm import tqdm
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin 
from scapy.all import PcapReader, IP, TCP, UDP, ICMP


class PacketLevelFieldFeature(BaseEstimator, TransformerMixin):
    def __init__(self):
        super().__init__() 

    def fit(self, X, y=None):
        return self 

    def transform(self, X):
        self.run_id = []

        # features straight from header
        self.ttl = []
        self.pkt_len = []

        # random fields features (Needs Further Processing in next steps)
        self.source_port = []
        self.ipid = []

        # Timing Features
        self.time = []
        self.pkt_type = []
        self.dest = []

        for run_id in tqdm(X['run_id'].unique()[:10]):
            full_path = f'pcaps/{run_id}.pcap'
            with PcapReader(full_path) as packets: 
                initial_time = None
                for packet_id, packet in enumerate(packets):

                    if packet.haslayer(TCP) or packet.haslayer(UDP) or packet.haslayer(ICMP):
                        self.run_id.append(run_id)

                        self.ttl.append(packet[IP].ttl)
                        self.pkt_len.append(packet[IP].len)

                        if TCP in packet:
                            self.source_port.append(packet[TCP].sport)
                        elif UDP in packet:
                            self.source_port.append(packet[UDP].sport)
                        else:
                            self.source_port.append(0) # this is the special case for ICMP layer which do not have source port
                        self.ipid.append(packet[IP].id)
                        
                        if initial_time is None: 
                            initial_time = packet.time
                        self.time.append(float(packet.time - initial_time))

                        if TCP in packet and packet[TCP].flags.S and not packet[TCP].flags.A:
                            self.pkt_type.append('SYN')
                        elif TCP in packet and packet[TCP].flags.S and packet[TCP].flags.A:
                            self.pkt_type.append('SYN_ACK')
                        elif TCP in packet and packet[TCP].flags.R and not packet[TCP].flags.A:
                            self.pkt_type.append('RST')
                        elif TCP in packet and packet[TCP].flags.R and packet[TCP].flags.A:
                            self.pkt_type.append("RST ACK")
                        elif ICMP in packet and packet[ICMP].type == 3:
                            self.pkt_type.append("ICMP Unreachable")
                        elif TCP in packet:
                            self.pkt_type.append("TCP")
                        elif UDP in packet:
                            self.pkt_type.append("UDP")
                        else:
                            self.pkt_type.append("NONE")

                        self.dest.append( packet[IP].dst)
        df =  pd.DataFrame({
            'run_id': self.run_id,
            'relative_time': self.time,

            'ttl': self.ttl,
            'pkt_len': self.pkt_len,
            
            'source_port': self.source_port,
            'ip_id': self.ipid,
            'packet_type': self.pkt_type,
            'dest': self.dest,
        })
        df = X.merge(df, on='run_id', how='inner')
        return df

if __name__ == "__main__":
    pcaps_file= [os.path.join('pcaps', p) for p in os.listdir('pcaps') if p.startswith('0')]
    print(pcaps_file)
    field_feature_extractor = PacketLevelFieldFeature()
    data = field_feature_extractor.fit_transform(pcaps_file[5:6])
    print(data)