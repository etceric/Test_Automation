#!/usr/bin/env python3
import random
import time
import logging
from gps_parser import GpsParser  # Import from same directory
from instruments import RWPA8000_Atten, RohdeSchwarzSMBV100B

port='COM24'
baudrate=115200

def setup_logging():
    
    # More advanced logger setup to log to both file and console
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # File handler (DEBUG level)
    file_handler = logging.FileHandler('debug.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler (INFO level - less verbose)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)  # Only INFO and above to console
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

if __name__ == "__main__":
    
    logging.info("Starting GNSS Signal Simulation and GPS Parsing")
    # Initialize logging & instruments
    setup_logging()
    # Instrument addresses - update these for your setup
    vsg_address = 'TCPIP::169.254.2.20::inst0::INSTR'
    attenuator_address = 'USB0::0x8421::0x6014::F448D3CD::INSTR'
    debug_gps = True  # Set to True to enable debug prints in GpsParser
    num_attempts = 100  # Number of attempts to try GPS fix

    try:
        # Use instruments with context managers
        with RohdeSchwarzSMBV100B(vsg_address) as sig_gen, \
             RWPA8000_Atten(attenuator_address) as atten:
            gps = GpsParser(debug_gps)
            logging.debug("✓ All instruments connected")
            sig_gen.output_off() # GNSS off
            
            while True:
                for attempt in range(num_attempts):
                    logging.info(f"Begin, Attempt {attempt + 1}, to get GPS fix")
                    start_time = time.time()  # Record start time
                    
                    # Reset GPS parser state before each attempt
                    gps.fix_status = False
                    gps.last_fix_data = {}
                    gps.satellites_in_view = []
                    gps.fix_quality = {}
                    
                    # Configure signal generator and attenuator
                    sig_gen.set_power_level(-105.0)  # dBm, Setup GNSS sig at -100 dBm
                    atten.set_attenuation(20.0) # Set attenuation to 20 dB
                    logging.debug("Set GNSS signal with -100 dBm VSG power + 20 dB attenuation")
                    logging.debug("Effective power: -120 dBm")
                    
                    # Turn on signal generator output
                    sig_gen.output_on()
                    
                    # Keep running to allow GPS to lock
                    gps_info = gps.keep_reading_nmea(port, baudrate)
                    elapsed = time.time() - start_time  # Calculate elapsed time
                    
                    if gps.fix_status:
                        print(f"GNSS, got fix, {elapsed:.2f}, seconds")
                        logging.debug(f"GNSS, last GPS Info: {gps_info}")
                    else:
                        print(f"GNSS, failed to get fix, {elapsed:.2f}, seconds")
                    
                    sig_gen.output_off()
                    logging.info("GNSS simulation round done.")  
                    wait_time = 60 + random.uniform(0, 3600)  # Random wait between 2 to 5 seconds
                    logging.info(f"Waiting for {wait_time:.2f} seconds before next attempt.")
                    time.sleep(wait_time)  # Wait before next attempt

                if gps.fix_status:
                    logging.info("GPS fix acquired successfully.")
                    logging.info(f"Fix Data: {gps.last_fix_data}")
                    logging.info(f"Satellites in View: {gps.satellites_in_view}")
                    logging.info(f"Fix Quality: {gps.fix_quality}")
                else:
                    logging.warning("Failed to acquire GPS fix after attempts.")
                
                user_input = input("Press 'q' to quit or Enter to run another simulation round: ")
                if user_input.lower() == 'q':
                    logging.info("Exiting GNSS simulation loop.")
                    break
 
            # Clean shutdown happens automatically due to context managers
            
    except Exception as e:
        logging.error(f"Error: {e}")

    finally:
        logging.info("GNSS test completed")
        