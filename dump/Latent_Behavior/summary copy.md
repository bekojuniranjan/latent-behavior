# Cross Validation Evaluation report

### Overall Metrics Evaluation
| Metric | Value |
| --- | --- |
| accuracy | 0.9994722955145119 |
| macro_f1 | 0.9980067122823643 |
### Confusion Matrix

![Confusion Matrix](dump/Latent_Behavior/confusion_matrix.png)



### Tool Level Evaluation Metrics

|              |   precision |   recall |   f1-score |      support |
|:-------------|------------:|---------:|-----------:|-------------:|
| go           |    0.999813 | 0.998882 |   0.999347 |  5366        |
| hping3       |    1        | 0.999635 |   0.999817 |  5476        |
| masscan      |    0.993464 | 0.997812 |   0.995633 |   457        |
| metasploit   |    1        | 1        |   1        |   858        |
| nmap         |    1        | 1        |   1        |  4744        |
| scapy        |    1        | 1        |   1        |  5213        |
| zmap         |    0.987322 | 0.995208 |   0.991249 |   626        |
| accuracy     |    0.999472 | 0.999472 |   0.999472 |     0.999472 |
| macro avg    |    0.997228 | 0.998791 |   0.998007 | 22740        |
| weighted avg |    0.999476 | 0.999472 |   0.999473 | 22740        |


### Metrics Group by Attack

|    | attack   |   accuracy |   macro_f1 |     n |
|---:|:---------|-----------:|-----------:|------:|
|  0 | syn      |   0.999583 |   0.998647 | 11991 |
|  1 | udp      |   0.999349 |   0.996931 | 10749 |


### Metrics Group by Mode

|    | mode   |   accuracy |   macro_f1 |    n |
|---:|:-------|-----------:|-----------:|-----:|
|  0 | closed |   0.999475 |   0.998347 | 7614 |
|  1 | open   |   0.999199 |   0.997295 | 7487 |
|  2 | silent |   0.999738 |   0.99838  | 7639 |


### Metrics Group by Rate Tier

|    | rate_pps   |   accuracy |   macro_f1 |    n |
|---:|:-----------|-----------:|-----------:|-----:|
|  0 | 100        |   0.999455 |   0.998079 | 7338 |
|  1 | 1000       |   0.999863 |   0.999047 | 7284 |
|  2 | max        |   1        |   1        |  858 |
|  3 | mmax       |   0.999036 |   0.995898 | 7260 |


### Attack Level F1-Score Value for each Tool

| tool       |      SYN |        UDP |   Combined |
|:-----------|---------:|-----------:|-----------:|
| go         | 0.999257 |   0.999439 |   0.999347 |
| hping3     | 0.999817 |   0.999817 |   0.999817 |
| masscan    | 0.997802 |   0.993492 |   0.995633 |
| metasploit | 1        | nan        |   1        |
| nmap       | 1        |   1        |   1        |
| scapy      | 1        |   1        |   1        |
| zmap       | 0.993651 |   0.988836 |   0.991249 |
### Attack Level Heatmap

![Attack Level Heatmap](dump/Latent_Behavior/attack_level_heat_map.png)
