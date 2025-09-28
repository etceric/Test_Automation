import pyvisa
from typing import Optional, Union, Dict

class ProgrammableAttenuator:
    """Attenuator class (from previous example)"""
    
    def __init__(self, visa_address: str, timeout: int = 2000):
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
            print(f"Connected to attenuator: {self.get_id()}")
            return True
        except pyvisa.Error as e:
            print(f"Attenuator connection error: {e}")
            return False
    
    def disconnect(self):
        if self.instrument and self.is_connected:
            self.instrument.close()
            self.is_connected = False
            print("Disconnected from attenuator")
    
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
            raise ConnectionError("Attenuator not connected")
    
    def query(self, command: str) -> str:
        if self.is_connected:
            return self.instrument.query(command).strip()
        else:
            raise ConnectionError("Attenuator not connected")
    
    def set_attenuation(self, attenuation_db: float, channel: Optional[int] = None):
        if channel is not None:
            command = f"ATT{channel} {attenuation_db}"
        else:
            command = f"ATT {attenuation_db}"
        self.write(command)
        print(f"Attenuator set to {attenuation_db} dB" + 
              (f" on channel {channel}" if channel else ""))
    
    def get_attenuation(self, channel: Optional[int] = None) -> float:
        if channel is not None:
            response = self.query(f"ATT{channel}?")
        else:
            response = self.query("ATT?")
        try:
            return float(response)
        except ValueError:
            print(f"Unexpected response: {response}")
            return 0.0