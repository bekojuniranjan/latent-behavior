# Cross Validation Evaluation report

### Overall Metrics Evaluation
| Metric | Value |
| --- | --- |
| accuracy | 0.9996921723834653 |
| macro_f1 | 0.9985973753974131 |
### Confusion Matrix

![Confusion Matrix](dump/Latent_Behavior/confusion_matrix.png)



### Tool Level Evaluation Metrics

|              |   precision |   recall |   f1-score |      support |
|:-------------|------------:|---------:|-----------:|-------------:|
| go           |    0.999814 | 0.999814 |   0.999814 |  5366        |
| hping3       |    1        | 0.999635 |   0.999817 |  5476        |
| masscan      |    0.991304 | 0.997812 |   0.994547 |   457        |
| metasploit   |    1        | 1        |   1        |   858        |
| nmap         |    1        | 1        |   1        |  4744        |
| scapy        |    1        | 1        |   1        |  5213        |
| zmap         |    0.9968   | 0.995208 |   0.996003 |   626        |
| accuracy     |    0.999692 | 0.999692 |   0.999692 |     0.999692 |
| macro avg    |    0.998274 | 0.998924 |   0.998597 | 22740        |
| weighted avg |    0.999693 | 0.999692 |   0.999692 | 22740        |


### Metrics Group by Attack

|    | attack   |   accuracy |   macro_f1 |     n |
|---:|:---------|-----------:|-----------:|------:|
|  0 | syn      |   0.999833 |   0.999406 | 11991 |
|  1 | udp      |   0.999535 |   0.997427 | 10749 |


### Metrics Group by Mode

|    | mode   |   accuracy |   macro_f1 |    n |
|---:|:-------|-----------:|-----------:|-----:|
|  0 | closed |   0.999606 |   0.998614 | 7614 |
|  1 | open   |   0.999733 |   0.998805 | 7487 |
|  2 | silent |   0.999738 |   0.99838  | 7639 |


### Metrics Group by Rate Tier

|    | rate_pps   |   accuracy |   macro_f1 |    n |
|---:|:-----------|-----------:|-----------:|-----:|
|  0 | 100        |   0.999591 |   0.998397 | 7338 |
|  1 | 1000       |   0.999863 |   0.999047 | 7284 |
|  2 | max        |   1        |   1        |  858 |
|  3 | mmax       |   0.999587 |   0.997658 | 7260 |


### Attack Level F1-Score Value for each Tool

| tool       |      SYN |        UDP |   Combined |
|:-----------|---------:|-----------:|-----------:|
| go         | 0.999814 |   0.999813 |   0.999814 |
| hping3     | 0.999817 |   0.999817 |   0.999817 |
| masscan    | 0.997802 |   0.991342 |   0.994547 |
| metasploit | 1        | nan        |   1        |
| nmap       | 1        |   1        |   1        |
| scapy      | 1        |   1        |   1        |
| zmap       | 0.998405 |   0.99359  |   0.996003 |
### Attack Level Heatmap

![Attack Level Heatmap](dump/Latent_Behavior/attack_level_heat_map.png)
