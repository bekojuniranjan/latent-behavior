### Install Package using UV 

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```


### Install all dependencies using the UV 
```
uv sync
```

### Activate the environment 
```
source .venv/bin/activate
```

### Run the project in two phase

```
python3 -m src.latent_behavior.main.feature_extraction --run_name Latent_Behavior_experiment_random_forest 
python3 -m src.latent_behavior.main.cross_val --from_run_name Latent_Behavior_experiment_random_forest --model_type random_forest --split group_kfold

```

### For debugger 
```
c for continute
n for next line 
q for quit
```

### Project Directory Structure

```
├── attack
│   ├── attacker.startup
│   ├── capture
│   │   ├── analyze.sh
│   │   └── capture.sh
│   ├── docker-compose.yml
│   ├── Dockerfile.attacker
│   ├── lab.conf
│   ├── params.env
│   ├── README.md
│   ├── target1.startup
│   ├── target2.startup
│   └── tools
│       ├── 01_scapy_syn.py
│       ├── 02_hping3_syn.sh
│       ├── 03_msf_syn.rb
│       ├── 03_msf_syn.rc
│       ├── 04_masscan_syn.sh
│       ├── 05_zmap_syn.sh
│       └── 06_gopacket_syn.go
├── capture
│   ├── analyze.sh
│   └── capture.sh
├── dump
│   └── Latent_Experiment_SVC       # for example only
│       ├── eval.csv
│       ├── params.yaml
│       ├── X_data.csv
│       └── y_data.npy
├── logs
│   └── log.log                     # this file is creaed automatically
├── notebook                        # Test and experiments are done in notebook
│   ├── feature_from_pcap.ipynb
│   └── time_based_split.ipynb
├── pcaps                           # All the pcaps are stored here, after running all the experiments
│   ├── 01_gopacket.pcap
│   ├── 01_hping3.pcap
│   ├── 01_masscan.pcap
│   ├── 01_msf.pcap
│   ├── 01_scapy.pcap
│   ├── 01_zmap.pcap
│   ├── 02_gopacket.pcap
│   ├── 02_masscan.pcap
│   ├── 02_msf.pcap
│   ├── 02_scapy.pcap
│   ├── 02_zmap.pcap
│   ├── 03_gopacket.pcap
│   ├── 03_hping3.pcap
│   ├── 03_masscan.pcap
│   ├── 03_msf.pcap
│   ├── 03_scapy.pcap
│   ├── 03_zmap.pcap
│   ├── runs.csv
│   └── scapy.pcap
├── src                             # All the Analysis and Machine learning works are done here
│   └── latent_behavior
│       ├── factory.py              # The main factory for preprocess, and cross-validation
│       ├── feature                 # All feature extraction script resides here
│       │   ├── feature_selector.py
│       │   ├── feature_union.py
│       │   ├── field_feature.py
│       │   ├── max_scaler.py
│       │   └── timing_feature.py
│       ├── logger.py               
│       ├── main
│       │   └── cross_val.py        # Main Entry point
│       ├── metrics.py              # all metrics lives here, Overall evaluation, tool-level evaluation, and attack-level evaluation
│       ├── params.yaml             # all parameters required for feature engineering and training
│       ├── time_based_split.py     # Data split for Time-based 
│       └── utils.py
├── pyproject.toml
├── README.md
├── uv.lock
```