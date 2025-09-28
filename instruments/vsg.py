import pyvisa
import time
from typing import Optional, Union, Dict

class VectorSignalGenerator:
    """VSG class (from previous example)"""
    
    def __init__(self, visa_address: str, timeout: int = 10000):
        self.visa_address = visa_address
        self.timeout = timeout
        self.instrument = None
        self.is_connected = False
        
    def connect(self) -> bool:
        try:
            self.rm = pyvisa.ResourceManager()
            self.instrument = self.rm.open_resource(self.visa_address)
            self.instrument.timeout = self.timeout
            self.instrument.write_termination = '\n'
            self.instrument.read_termination = '\n'
            self.is_connected = True
            print(f"Connected to VSG: {self.get_id()}")
            return True
        except pyvisa.Error as e:
            print(f"VSG connection error: {e}")
            return False
    
    def disconnect(self):
        if self.instrument and self.is_connected:
            self.output_off()
            self.instrument.close()
            self.is_connected = False
            print("Disconnected from VSG")
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False
    
    def get_id(self) -> str:
        return self.query("*IDN?") if self.is_connected else "Not connected"
    
    def write(self, command: str):
        if self.is_connected:
            self.instrument.write(command)
        else:
            raise ConnectionError("VSG not connected")
    
    def query(self, command: str) -> str:
        if self.is_connected:
            return self.instrument.query(command).strip()
        else:
            raise ConnectionError("VSG not connected")
    
    def output_on(self):
        self.write("OUTP ON")
        time.sleep(0.5)
        print("VSG output ON")
    
    def output_off(self):
        self.write("OUTP OFF")
        print("VSG output OFF")
    
    def set_power_level(self, power: Union[float, str]):
        if isinstance(power, (int, float)):
            self.write(f"POW:LEV {power}dBm")
        else:
            self.write(f"POW:LEV {power}")
        print(f"VSG power set to {power} dBm")
    
    def set_frequency(self, frequency: Union[float, str]):
        if isinstance(frequency, (int, float)):
            self.write(f"FREQ {frequency}Hz")
        else:
            self.write(f"FREQ {frequency}")
        print(f"VSG frequency set to {frequency}")
    
    def setup_gnss_simulation(self, power: float = -110, output_enabled: bool = True):
        """Basic GNSS setup"""
        self.set_power_level(power)
        self.set_frequency(1.57542e9)  # GPS L1 frequency
        
        if output_enabled:
            self.output_on()
        else:
            self.output_off()
        
        print(f"GNSS simulation setup: {power} dBm")