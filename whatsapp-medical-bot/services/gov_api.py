# Mock government health API helper.
# Replace with real endpoints & authentication as required by the target country.
import random

def get_gov_health_info(location='global'):
    # In production, call the real government API using requests and proper auth.
    # This function returns a small example advisory payload.
    possible = [
        {'advisory': 'No active outbreaks reported in your area.'},
        {'advisory': 'Increase in dengue cases reported in your area. Take mosquito precautions.'},
        {'advisory': 'Seasonal influenza activity is high. Consider vaccination if eligible.'}
    ]
    return random.choice(possible)
