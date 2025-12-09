import pyvisa
import time
from typing import List, Dict  #Optional, Union,
import pyvisa
import time
from typing import Optional, Union, List, Dict

class RohdeSchwarzSMBV100B:
    """
    R&S SMBV100B Vector Signal Generator controller
    Using verified R&S SCPI commands
    """
    
    def __init__(self, visa_address: str, timeout: int = 10000):
        self.visa_address = visa_address
        self.timeout = timeout
        self.instrument = None
        self.is_connected = False
        
    def connect(self) -> bool:
        try:
            self.rm = pyvisa.ResourceManager()
            self.instrument = self.rm.open_resource(self.visa_address)
            
            # R&S instruments typically use these settings
            self.instrument.timeout = self.timeout
            self.instrument.write_termination = '\n'
            self.instrument.read_termination = '\n'

            # Verify connection
            idn = self.get_id()
            if 'SMBV100B' in idn:
                self.is_connected = True
                print(f"Connected to: {idn}")
                return True
            else:
                print(f"Connected to unexpected instrument: {idn}")
                return False
                
        except pyvisa.Error as e:
            print(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        if self.instrument and self.is_connected:
            self.output_off()
            self.instrument.close()
            self.is_connected = False
            print("Disconnected from instrument")
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False
    
    def write(self, command: str):
        if self.is_connected:
            self.instrument.write(command)
        else:
            raise ConnectionError("Instrument not connected")
    
    def query(self, command: str) -> str:
        if self.is_connected:
            return self.instrument.query(command)
        else:
            raise ConnectionError("Instrument not connected")
    
    def get_id(self) -> str:
        return self.instrument.query('*IDN?')
    
    # # Basic RF Control (verified R&S commands)
    # def reset(self):
    #     self.write('*RST')
    #     time.sleep(3)  # R&S instruments need time after reset
    
    def output_on(self):
        # self.write('OUTP:STAT ON')
        self.write('OUTP ON')
        time.sleep(0.5)
    
    def output_off(self):
        # self.write('OUTP:STAT OFF')
        self.write('OUTP OFF')
        
    # def set_frequency(self, frequency: float):
    #     self.write(f'SOUR:FREQ:CW {frequency}')

    def set_power_level(self, power: float):
        # self.write(f'SOUR:POW:POW {power}') # GNSS specific
        self.write(f'POW:LEV {power}dBm')
        # [:SOURce<hw>]:BB:GNSS:POWer:REFerence # <ReferencePower>
        # [:SOURce<hw>]:BB:GNSS:SVID:GPS:LIST:ALL? # on page 433 of the manual
        
    # GNSS Simulation Commands (R&S specific)
    def select_gnss_application(self):
        """Select GNSS application mode"""
        self.write('SOUR:BB:GNSS:PRES GPS')
    
    def load_gnss_scenario(self, filename: str):
        """Load GNSS scenario file"""
        self.write(f'MMEM:LOAD:SCEN "{filename}"')
    
    def start_gnss_simulation(self):
        """Start GNSS scenario playback"""
        self.write('SOUR:BB:GNSS:SCEN:PLAY:EXEC ON')
    
    def stop_gnss_simulation(self):
        """Stop GNSS scenario playback"""
        self.write('SOUR:BB:GNSS:SCEN:PLAY:EXEC OFF')
    
    def set_gnss_signal_power(self, signal: str, power: float):
        """Set power for specific GNSS signal"""
        self.write(f'SOUR:BB:GNSS:SIGN:POW "{signal}", {power}')
    
    # Quick setup method
    def setup_basic_gnss(self, power: float = -110, frequency: float = 1.57542e9):
        """Quick setup for basic GNSS testing"""
        print("Setting up basic GNSS...")
        
        self.reset()
        time.sleep(2)
        
        # Configure RF path
        self.set_frequency(frequency)
        self.set_power_level(power)
        
        # Setup GNSS
        self.select_gnss_application()
        
        # Enable RF output
        self.output_on()
        
        print(f"GNSS setup complete: {frequency/1e9} GHz, {power} dBm")
    
    def get_status(self) -> Dict:
        """Get instrument status"""
        if not self.is_connected:
            return {"status": "disconnected"}
        
        try:
            return {
                "id": self.get_id(),
                "output": self.query('OUTP:STAT?'),
                "frequency": self.query('SOUR:FREQ:CW?'),
                "power": self.query('SOUR:POW:POW?'),
                # "gnss_state": self.query('SOUR:BB:GNSS:SCEN:PLAY:EXEC?')
            }
        except Exception as e:
            return {"error": str(e)}

# Simple function to open VISA connection and send SICL commands without using the class
def openVisa(addVisa):
    # Initialize VISA resource manager
    rm = pyvisa.ResourceManager()

    # Open connection to the myVSG
    # myVSG = rm.open_resource("USB0::0x8421::0x6014::F448D3CD::INSTR")
    myVSG = rm.open_resource(addVisa)

    # Optional: Set timeout and termination characters
    myVSG.timeout = 2000  # in milliseconds
    myVSG.write_termination = '\n'
    myVSG.read_termination = '\n'

    # Identify the device
    print("Device ID:", myVSG.query("*IDN?"))

    # Example SCPI command to start GNSS simulation
    myVSG.write('OUTP OFF')
    myVSG.write('OUTP ON')
    myVSG.write('POW:LEV -110dBm')
    
    # Close connection
    myVSG.close()

# Only runs when executed directly
if __name__ == "__main__":
    print("Running GNSS test...")
    addVSG = 'TCPIP::169.254.2.20::inst0::INSTR'
    DEBUG = False
    # Call A function to test VISA connection
    if DEBUG:
        openVisa(addVSG)
    else:
    # def main_context():
        with RohdeSchwarzSMBV100B(addVSG) as myVSG:
            if not myVSG.is_connected:
                print("Failed to connect to the instrument.")
                exit(1)
            
            # myVSG.setup_basic_gnss(power=-105, frequency=1.57542e9)
            myVSG.set_power_level(-115)
            myVSG.output_on()
            
            # status = myVSG.get_status()
            # print(f"Status : {status}")
            # time.sleep(1)
            
            input("Press Enter to stop GNSS simulation...")
            myVSG.output_off()
             
    # Call A function to test VISA connection
    # openVisa(myVSG)

    

