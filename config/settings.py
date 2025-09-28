# Instrument configuration
INSTRUMENT_CONFIG = {
    'vsg': {
        'address': 'TCPIP::169.254.2.20::inst0::INSTR',
        'timeout': 10000
    },
    'attenuator': {
        'address': 'USB0::0x8421::0x6014::F448D3CD::INSTR', 
        'timeout': 2000
    }
}

# Test parameters
TEST_PARAMETERS = {
    'gnss_frequency': 1.57542e9,  # GPS L1
    'power_levels': [-110, -100, -90, -80],
    'attenuation_levels': [0, 10, 20, 30],
    'settling_time': 2.0  # seconds between changes
}