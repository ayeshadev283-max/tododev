"""Direct test to check environment variable loading"""

import os
from dotenv import dotenv_values

# Method 1: Load using dotenv_values to see raw content
env_vars = dotenv_values("../.env")
print("Environment variables loaded with dotenv_values:")
for key, value in env_vars.items():
    print(f"  {key}: {value}")

print()

# Method 2: Check current environment
print("Current environment variables:")
for key in ['DATABASE_URL']:
    value = os.environ.get(key)
    print(f"  {key}: {value}")

print()

# Method 3: Manually read and set the environment
print("Manually setting DATABASE_URL from .env file:")
with open('../.env', 'r') as f:
    for line in f:
        if line.strip() and '=' in line and not line.strip().startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value
            print(f"  Set {key} = {value}")

print()
print(f"After manual setting - DATABASE_URL: {os.environ.get('DATABASE_URL')}")