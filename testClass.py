#!/usr/bin/env python3
"""
GNSS Test System - Controls VSG and Attenuator for receiver testing
"""

import time
import sys
import os
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='app.log',  # Add this line
    filemode='a'  # 'a' for append, 'w' for overwrite (optional)
)

# Add the instruments package to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'instruments'))

from instruments import ProgAtten, RohdeSchwarzSMBV100B
from config.settings import INSTRUMENT_CONFIG, TEST_PARAMETERS


class GNSSTestSystem:
    """Main test system that coordinates VSG and attenuator"""
    
    def __init__(self):
        self.vsg = None
        self.attenuator = None
        self.test_results = []
    
    def initialize_instruments(self):
        """Initialize both instruments"""
        logging.info("Initializing instruments...")
        
        try:
            # Initialize VSG
            vsg_config = INSTRUMENT_CONFIG['vsg']
            self.vsg = RohdeSchwarzSMBV100B(
                visa_address=vsg_config['address'],
                timeout=vsg_config['timeout']
            )
            
            # Initialize attenuator
            atten_config = INSTRUMENT_CONFIG['attenuator']
            self.attenuator = ProgAtten(
                visa_address=atten_config['address'],
                timeout=atten_config['timeout']
            )
            
            print("✓ Instruments initialized successfully")
            return True
            
        except Exception as e:
            print(f"✗ Instrument initialization failed: {e}")
            return False
    
    def run_basic_test(self):
        """Run basic functionality test"""
        print("\n" + "="*50)
        print("Running Basic Functionality Test")
        print("="*50)
        
        try:
            # Connect to instruments using context managers
            with self.vsg as vsg, self.attenuator as atten:
                # Test VSG basic functions
                print("\n1. Testing VSG...")
                vsg.setup_gnss_simulation(power=-110, output_enabled=True)
                time.sleep(1)
                
                # Test attenuator basic functions
                print("\n2. Testing Attenuator...")
                atten.set_attenuation(10.0)
                actual_atten = atten.get_attenuation()
                print(f"   Set attenuation: 10.0 dB, Readback: {actual_atten} dB")
                
                # Test combined operation
                print("\n3. Testing combined operation...")
                self._test_power_combination(vsg, atten, vsg_power=-100, atten_db=20)
                
                print("\n✓ Basic test completed successfully")
                
        except Exception as e:
            print(f"✗ Basic test failed: {e}")
            return False
        
        return True
    
    def run_power_sweep_test(self):
        """Run power sweep test using both instruments"""
        print("\n" + "="*50)
        print("Running Power Sweep Test")
        print("="*50)
        
        try:
            with self.vsg as vsg, self.attenuator as atten:
                # Set fixed VSG power
                base_power = -70
                vsg.setup_gnss_simulation(power=base_power, output_enabled=True)
                
                # Sweep attenuation to simulate different power levels
                attenuation_levels = TEST_PARAMETERS['attenuation_levels']
                settling_time = TEST_PARAMETERS['settling_time']
                
                print(f"Base VSG power: {base_power} dBm")
                print("Sweeping attenuation...")
                
                for atten_db in attenuation_levels:
                    # Set attenuation
                    atten.set_attenuation(atten_db)
                    
                    # Calculate effective power
                    effective_power = base_power - atten_db
                    
                    # Wait for settling
                    time.sleep(settling_time)
                    
                    # Record test point
                    test_point = {
                        'vsg_power': base_power,
                        'attenuation': atten_db,
                        'effective_power': effective_power,
                        'timestamp': time.time()
                    }
                    self.test_results.append(test_point)
                    
                    print(f"  Attenuation: {atten_db:2d} dB → Effective Power: {effective_power:6.1f} dBm")
                
                print("✓ Power sweep completed")
                
        except Exception as e:
            print(f"✗ Power sweep test failed: {e}")
            return False
        
        return True
    
    def _test_power_combination(self, vsg, attenuator, vsg_power: float, atten_db: float):
        """Test specific power and attenuation combination"""
        print(f"Testing VSG: {vsg_power} dBm + Attenuator: {atten_db} dB")
        
        # Set VSG power
        vsg.set_power_level(vsg_power)
        
        # Set attenuation
        attenuator.set_attenuation(atten_db)
        
        # Calculate effective power
        effective_power = vsg_power - atten_db
        
        # Wait for settling
        time.sleep(TEST_PARAMETERS['settling_time'])
        
        print(f"  Effective power to DUT: {effective_power} dBm")
        
        return effective_power
    
    def run_receiver_sensitivity_test(self):
        """Simulate receiver sensitivity test"""
        print("\n" + "="*50)
        print("Running Receiver Sensitivity Test")
        print("="*50)
        
        try:
            with self.vsg as vsg, self.attenuator as atten:
                # Start with high power (easy for receiver to acquire)
                vsg.setup_gnss_simulation(power=-80, output_enabled=True)
                atten.set_attenuation(0)
                time.sleep(3)  # Let receiver acquire signal
                
                # Gradually decrease power to find sensitivity limit
                power_steps = [-85, -90, -95, -100, -105, -110, -115, -120]
                
                print("Gradually decreasing power to find sensitivity limit...")
                
                for target_power in power_steps:
                    # Adjust attenuation to achieve target power
                    current_vsg_power = -80  # Our fixed VSG power
                    required_attenuation = current_vsg_power - target_power
                    
                    atten.set_attenuation(required_attenuation)
                    print(f"Target: {target_power} dBm, Attenuation: {required_attenuation} dB")
                    
                    # Here you would interface with your GNSS receiver
                    # For now, we'll just wait and simulate
                    time.sleep(5)
                    
                    # Simulate receiver status check
                    # In real application, you'd query your receiver here
                    print(f"  [Simulation] Testing at {target_power} dBm...")
                
                print("✓ Sensitivity test sequence completed")
                
        except Exception as e:
            print(f"✗ Sensitivity test failed: {e}")
            return False
        
        return True
    
    def print_test_summary(self):
        """Print summary of test results"""
        print("\n" + "="*50)
        print("Test Summary")
        print("="*50)
        
        if not self.test_results:
            print("No test results to display")
            return
        
        print(f"Total test points: {len(self.test_results)}")
        print("\nTest Results:")
        for i, result in enumerate(self.test_results, 1):
            print(f"  {i:2d}. VSG: {result['vsg_power']:5.1f} dBm + "
                  f"Atten: {result['attenuation']:2d} dB = "
                  f"Effective: {result['effective_power']:6.1f} dBm")
    
    def shutdown(self):
        """Safe shutdown of all instruments"""
        print("\nShutting down test system...")
        
        if self.vsg and self.vsg.is_connected:
            self.vsg.disconnect()
        
        if self.attenuator and self.attenuator.is_connected:
            self.attenuator.disconnect()
        
        print("Test system shutdown complete")


def main():
    """Main program execution"""
    print("GNSS Test System Starting Up...")
    print("="*50)
    
    # Create test system
    test_system = GNSSTestSystem()
    
    try:
        # Initialize instruments
        if not test_system.initialize_instruments():
            print("Failed to initialize instruments. Exiting.")
            return
        
        # Run tests
        tests = [
            test_system.run_basic_test,
            test_system.run_power_sweep_test,
            test_system.run_receiver_sensitivity_test
        ]
        
        for test_func in tests:
            if not test_func():
                print(f"Test failed: {test_func.__name__}")
                break
            time.sleep(1)  # Brief pause between tests
        
        # Print results
        test_system.print_test_summary()
        
        print("\n" + "="*50)
        print("All Tests Completed Successfully!")
        print("="*50)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
    finally:
        test_system.shutdown()


if __name__ == "__main__":
    main()