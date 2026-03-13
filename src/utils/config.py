# config.py

import os
import json

def load_config(file_path):
    with open(file_path, 'r') as config_file:
        return json.load(config_file)

def get_env_variable(var_name):
    return os.getenv(var_name)

def get_database_config():
    return {
        'host': get_env_variable('DB_HOST'),
        'port': get_env_variable('DB_PORT'),
        'user': get_env_variable('DB_USER'),
        'password': get_env_variable('DB_PASSWORD'),
        'database': get_env_variable('DB_NAME')
    }

def get_api_keys():
    return {
        'grok_api_key': get_env_variable('GROK_API_KEY'),
        'another_service_key': get_env_variable('ANOTHER_SERVICE_KEY')
    }