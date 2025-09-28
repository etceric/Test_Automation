#!/usr/bin/env python3
import serial
import time
import logging
from gps_parser import GpsParser  # Import from same directory
from instruments import RWPA8000_Atten, RohdeSchwarzSMBV100B

port='COM3'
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
    gps=GpsParser(debug_gps)

    try:
        # Use instruments with context managers
        with RohdeSchwarzSMBV100B(vsg_address) as sig_gen, \
             RWPA8000_Atten(attenuator_address) as atten:
            logging.debug("✓ All instruments connected")
            
            # Setup GNSS simulation
            sig_gen.set_power_level(-100.0)  # dBm, Setup GNSS sig at -100 dBm
            atten.set_attenuation(20.0) # Set attenuation to 20 dB
            logging.debug("GNSS signal with -100 dBm VSG power + 20 dB attenuation")
            logging.debug("Effective power: -120 dBm")
            
            # Turn on signal generator output
            sig_gen.output_on()
            start_time = time.time()  # Record start time
            logging.info("Starting GPS parser...")
            
            # Keep running to allow GPS to lock
            result = gps.keep_reading_nmea(port, baudrate)
            if not result:
                logging.warning("Failed to read NMEA data from GPS parser.")
                # Fallback to direct serial reading for testing
                logging.debug("Falling back to direct serial reading for testing.")
                with serial.Serial(port, baudrate, timeout=1) as ser:
                    time.sleep(2)  # Wait for serial connection to initialize
                    while True:
                        if ser.in_waiting:
                            line = ser.readline().decode('utf-8', errors='ignore').strip()
                            if line:
                                # Check for NMEA sentence types
                                logging.debug(line)
                                result = gps.parse_nmea_sentence(line)
                                if result:
                                    logging.info("Good GPS fix found!")
                                    break
                                else:
                                    logging.info("No GPS fix ...")
                        else:
                            pass  # No data waiting
            elapsed = time.time() - start_time
            logging.info(f"Elapsed time to get fix: {elapsed:.2f} seconds")
            
            input("Press Enter to stop...")
            
            # Clean shutdown happens automatically due to context managers
            
    except Exception as e:
        logging.error(f"Error: {e}")

        