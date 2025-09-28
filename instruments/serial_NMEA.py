import serial
import threading
import queue
import time
import json
from datetime import datetime

class SerialDataProcessor:
    def __init__(self, port, baudrate=115200):
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.data_queue = queue.Queue()
        self.running = False
        self.thread = None
        
    def connect(self):
        """Establish serial connection"""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            return True
        except serial.SerialException as e:
            print(f"Failed to connect: {e}")
            return False
    
    def start_reading(self):
        """Start reading data in a separate thread"""
        if not self.connect():
            return False
            
        self.running = True
        self.thread = threading.Thread(target=self._read_loop)
        self.thread.daemon = True
        self.thread.start()
        print(f"Started reading from {self.port}")
        return True
    
    def _read_loop(self):
        """Main reading loop running in separate thread"""
        buffer = ""
        
        while self.running:
            try:
                if self.serial_conn.in_waiting > 0:
                    # Read available data
                    raw_data = self.serial_conn.read(self.serial_conn.in_waiting)
                    data = raw_data.decode('utf-8', errors='ignore')
                    
                    # Handle line-by-line processing (common for sensors)
                    buffer += data
                    lines = buffer.split('\n')
                    
                    # Keep incomplete line in buffer
                    buffer = lines[-1]
                    
                    # Process complete lines
                    for line in lines[:-1]:
                        if line.strip():  # Skip empty lines
                            self._process_line(line.strip())
                
                time.sleep(0.01)
                
            except Exception as e:
                print(f"Error in read loop: {e}")
                time.sleep(1)
    
    def _process_line(self, line):
        """Process a complete line of data"""
        try:
            # Example: Parse sensor data in format "SENSOR_TYPE:VALUE:UNIT"
            if ':' in line:
                parts = line.split(':')
                if len(parts) >= 2:
                    sensor_type = parts[0]
                    value = parts[1]
                    
                    # Create processed data structure
                    processed_data = {
                        'timestamp': datetime.now().isoformat(),
                        'sensor_type': sensor_type,
                        'value': float(value) if self._is_float(value) else value,
                        'raw_data': line
                    }
                    
                    # Put in queue for main thread to handle
                    self.data_queue.put(processed_data)
                    
                    # Print for demonstration
                    print(f"[{processed_data['timestamp']}] {sensor_type}: {value}")
            
            else:
                # Handle simple data
                processed_data = {
                    'timestamp': datetime.now().isoformat(),
                    'raw_data': line
                }
                self.data_queue.put(processed_data)
                print(f"Received: {line}")
                
        except ValueError as e:
            print(f"Error processing line '{line}': {e}")
    
    def _is_float(self, value):
        """Check if string can be converted to float"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def get_data(self):
        """Get processed data from queue (non-blocking)"""
        try:
            return self.data_queue.get_nowait()
        except queue.Empty:
            return None
    
    def stop(self):
        """Stop reading and close connection"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
        print("Serial processor stopped")

# Usage Example
def main():
    # Create processor instance
    com_port = SerialDataProcessor('COM3', 115200)
    
    try:
        # Start reading
        if com_port.start_reading():
            print("Press Ctrl+C to stop...")
            
            check_port = True
            # Main loop to handle processed data
            while check_port:
                # Get processed data from queue
                data = com_port.get_data()
                if data:
                    # Do something with the processed data
                    print(data)
                    pass
                
                time.sleep(1) # Check every second
                
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        com_port.stop()

if __name__ == "__main__":
    main()