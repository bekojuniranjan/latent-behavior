import yaml

def get_param(path='src/latent_behavior/params.yaml'):
    with open(path, 'r') as file:
        return yaml.safe_load(file)


def save_param(data, path):
    with open(path, 'w') as file:
        yaml.dump(data, file)