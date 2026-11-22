import yaml

def get_param(path='src/latent_behavior/params.yaml'):
    with open(path, 'r') as file:
        return yaml.safe_load(file)