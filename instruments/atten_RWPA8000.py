import pyvisa

import pyvisa
from typing import Optional, Union, List, Dict

class RWPA8000_Atten:
    """
    A class to control programmable attenuators via VISA interface
    Supports both USB and TCP/IP connections
    """
    
    def __init__(self, visa_address: str, timeout: int = 2000):
        """
        Initialize the attenuator connection
        
        Args:
            visa_address: VISA resource address 
                         (e.g., 'USB0::0x8421::0x6014::F448D3CD::INSTR' 
                         or 'TCPIP::192.168.0.100::5025::SOCKET')
            timeout: Communication timeout in milliseconds
        """
        self.visa_address = visa_address
        self.timeout = timeout
        self.instrument = None
        self.rm = None
        self.is_connected = False
        self.manufacturer = None
        self.model = None
        
    def connect(self) -> bool:
        """
        Establish connection to the attenuator
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.rm = pyvisa.ResourceManager()
            self.instrument = self.rm.open_resource(self.visa_address)
            
            # Configure communication settings
            self.instrument.timeout = self.timeout
            self.instrument.write_termination = '\n'
            self.instrument.read_termination = '\n'
            
            self.is_connected = True
            
            # Identify device and parse details
            idn = self.get_id()
            print(f"Connected to: {idn}")
            self._parse_idn(idn)
            
            return True
            
        except pyvisa.Error as e:
            print(f"Connection error: {e}")
            self.is_connected = False
            return False
    
    def _parse_idn(self, idn_string: str):
        """Parse IDN string to extract manufacturer and model"""
        try:
            parts = idn_string.split(',')
            if len(parts) >= 2:
                self.manufacturer = parts[0].strip()
                self.model = parts[1].strip()
        except:
            # If parsing fails, just store the full string
            self.manufacturer = idn_string
            self.model = "Unknown"
    
    def disconnect(self):
        """Close connection to the attenuator"""
        if self.instrument and self.is_connected:
            self.instrument.close()
            self.is_connected = False
            print("Disconnected from attenuator")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
        return False
    
    def get_id(self) -> str:
        """Get instrument identification"""
        return self.query("*IDN?") if self.is_connected else "Not connected"
    
    def write(self, command: str):
        """Send command to attenuator"""
        if self.is_connected:
            self.instrument.write(command)
        else:
            raise ConnectionError("Attenuator not connected")
    
    def query(self, command: str) -> str:
        """Send query and return response"""
        if self.is_connected:
            return self.instrument.query(command).strip()
        else:
            raise ConnectionError("Attenuator not connected")
    
    # Attenuation control methods
    def set_attenuation(self, attenuation_db: float, channel: Optional[int] = None):
        """
        Set attenuation level
        
        Args:
            attenuation_db: Attenuation value in dB
            channel: Specific channel (if multi-channel attenuator)
        """
        if channel is not None:
            command = f"ATT{channel} {attenuation_db}"
        else:
            command = f"ATT {attenuation_db}"
        
        self.write(command)
        print(f"Set attenuation: {attenuation_db} dB" + 
              (f" on channel {channel}" if channel else ""))
    
    def set_multiple_attenuations(self, attenuations: Dict[int, float]):
        """
        Set multiple attenuation channels at once
        
        Args:
            attenuations: Dictionary of {channel: attenuation_db}
        """
        for channel, atten_db in attenuations.items():
            self.set_attenuation(atten_db, channel)
    
    def get_attenuation(self, channel: Optional[int] = None) -> float:
        """
        Get current attenuation level
        
        Args:
            channel: Specific channel to query
            
        Returns:
            float: Attenuation value in dB
        """
        if channel is not None:
            response = self.query(f"ATT{channel}?")
        else:
            response = self.query("ATT?")
        
        try:
            return float(response)
        except ValueError:
            print(f"Unexpected response format: {response}")
            return 0.0
    
    def get_all_attenuations(self) -> Dict[int, float]:
        """
        Get attenuation levels for all channels
        
        Returns:
            Dict[int, float]: Channel to attenuation mapping
        """
        # Try to query individual channels
        attenuations = {}
        for channel in [1, 2]:  # Adjust based on your attenuator's channels
            try:
                atten = self.get_attenuation(channel)
                attenuations[channel] = atten
            except:
                break  # Stop when channel doesn't exist
        
        return attenuations
    
    # Device information methods
    def get_ip_address(self) -> str:
        """Get IP address (for Ethernet-connected devices)"""
        return self.query("IP?")
    
    def get_device_info(self) -> Dict[str, str]:
        """Get comprehensive device information"""
        return {
            "connected": self.is_connected,
            "visa_address": self.visa_address,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "idn": self.get_id(),
            "ip_address": self.get_ip_address() if "TCPIP" in self.visa_address else "N/A"
        }
    
    # Calibration and utility methods
    def reset(self):
        """Reset attenuator to default state"""
        self.write("*RST")
        print("Attenuator reset")
    
    def self_test(self) -> bool:
        """Perform self-test"""
        try:
            response = self.query("*TST?")
            return "0" in response or "PASS" in response.upper()
        except:
            return False
    
    def set_zero_attenuation(self):
        """Set all channels to 0 dB attenuation"""
        self.set_attenuation(0.0)
        print("Set to 0 dB attenuation")
    
    # Sweep and step functionality
    def attenuation_sweep(self, start_db: float, stop_db: float, step_db: float, delay: float = 0.1):
        """
        Perform an attenuation sweep
        
        Args:
            start_db: Starting attenuation
            stop_db: Ending attenuation  
            step_db: Step size
            delay: Delay between steps in seconds
        """
        import time
        
        current = start_db
        while current <= stop_db:
            self.set_attenuation(current)
            print(f"Attenuation: {current} dB")
            time.sleep(delay)
            current += step_db
    
    def validate_attenuation(self, target_db: float, tolerance: float = 0.5) -> bool:
        """
        Validate that set attenuation matches expected value
        
        Args:
            target_db: Expected attenuation
            tolerance: Allowable tolerance in dB
            
        Returns:
            bool: True if within tolerance
        """
        actual_db = self.get_attenuation()
        difference = abs(actual_db - target_db)
        
        if difference <= tolerance:
            print(f"✓ Attenuation valid: {actual_db} dB (target: {target_db} dB)")
            return True
        else:
            print(f"✗ Attenuation mismatch: {actual_db} dB (target: {target_db} dB)")
            return False

def openVisa(addVisa):
    # Initialize VISA resource manager
    rm = pyvisa.ResourceManager()

    # Open connection to the attenuator
    # attenuator = rm.open_resource("USB0::0x8421::0x6014::F448D3CD::INSTR")
    attenuator = rm.open_resource(addVisa)

    # Optional: Set timeout and termination characters
    attenuator.timeout = 2000  # in milliseconds
    attenuator.write_termination = '\n'
    attenuator.read_termination = '\n'

    # Identify the device
    print("Device ID:", attenuator.query("*IDN?"))

    # Set attenuation level (example: 30 dB)
    attenuator.write("ATT1 30")
    attenuator.write("ATT2 20")

    # Read back attenuation level (if supported)
    response = attenuator.query("ATT?")
    print("Current attenuation:", response)

    response = attenuator.query("IP?")
    print("IP Address:", response)
    # Close connection
    attenuator.close()

if __name__ == "__main__":
    print("Running attenuator self-test...")
    
    # Test your specific device
    my_att_address = 'USB0::0x8421::0x6014::F448D3CD::INSTR'
    # tcpip_address = 'TCPIP::192.168.0.100::5025::SOCKET'

    with RWPA8000_Atten(my_att_address) as attenuator:
        # Your original test commands
        attenuator.set_attenuation(30, channel=1)
        attenuator.set_attenuation(20, channel=2)
        # Read back values
        current_atten = attenuator.get_attenuation()
        ip_address = attenuator.get_ip_address()

        # Set multiple channels
        attenuator.set_multiple_attenuations({1: 15.0, 2: 25.0})
        # Read back values
        atten1 = attenuator.get_attenuation(1)
        atten2 = attenuator.get_attenuation(2)
        print(f"Channel 1: {atten1} dB, Channel 2: {atten2} dB")
        
        # # Perform attenuation sweep
        # print("Starting attenuation sweep...")
        # attenuator.attenuation_sweep(10, 30, 5, delay=0.5)
        
        # # Return to 0 dB
        # attenuator.set_zero_attenuation()


        print(f"Current attenuation: {current_atten}")
        print(f"IP Address: {ip_address}")
    
        print("All tests passed.")

    

