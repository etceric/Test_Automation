import serial
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List

class GpsParser:
    """
    A class to parse NMEA sentences from GPS receivers
    """
    
    def __init__(self, debug: bool = False):
        self.DEBUG = debug
        self.last_fix_data = {}
        self.satellites_in_view = []
        self.fix_quality = {}
        self.fix_status = False  # True if we have a valid fix
        
    def has_good_fix(self, line: str) -> bool:
        """
        Check if any of the NMEA sentences indicate a good GPS fix
        Returns True if any sentence has a valid fix
        """
        if line.startswith('$GPGGA'):
            result = self.parse_gpgga(line)
            return result if isinstance(result, bool) else result.get('fix_status', False)
            
        elif line.startswith('$GPRMC'):
            result = self.parse_gprmc(line)
            return result if isinstance(result, bool) else result.get('fix_status', False)
            
        elif line.startswith('$GPGSA'):
            result = self.parse_gpgsa(line)
            return result if isinstance(result, bool) else result.get('fix_status', False)
            
        elif line.startswith('$GPGSV'):
            result = self.parse_gpgsv(line)
            # GSV doesn't directly indicate fix, but we store satellite data
            return False  # GSV doesn't provide fix status
            
        else:
            if self.DEBUG:
                print(f"Unsupported NMEA sentence: {line.split(',')[0]}")
            return False
    
    # Parse one senetence at a time
    def parse_nmea_sentence(self, line: str) -> Optional[Dict[str, Any]]:
        """
        Parse any NMEA sentence and return structured data
        """
        line = line.strip()
        
        if not line.startswith('$'):
            return None
            
        # Remove checksum if present
        if '*' in line:
            line = line.split('*')[0]
        
        if line.startswith('$GPGGA'):
            return self.parse_gpgga(line)
        elif line.startswith('$GPRMC'):
            return self.parse_gprmc(line)
        elif line.startswith('$GPGSA'):
            return self.parse_gpgsa(line)
        elif line.startswith('$GPGSV'):
            return self.parse_gpgsv(line)
        else:
            if self.DEBUG:
                print(f"Unsupported NMEA sentence: {line.split(',')[0]}")
            return None
    
    def parse_gpgga(self, line: str) -> Optional[Dict[str, Any]]:
        """Enhanced GPGGA parser (your code here)"""
        fields = line.split(',')
        
        if len(fields) < 10:
            if self.DEBUG:
                print(f"Malformed GPGGA line: {line}")
            return None
        
        try:
            # Your enhanced GPGGA parsing code here
            time_utc = fields[1] if fields[1] else None
            lat = fields[2]      
            lat_dir = fields[3]  
            lon = fields[4]      
            lon_dir = fields[5]  
            fix_quality = fields[6]
            satellites_tracked = int(fields[7]) if fields[7] else 0
            hdop = float(fields[8]) if fields[8] else None
            altitude = float(fields[9]) if fields[9] else None
            
            GNSS_fix = fix_quality in ['1', '2', '4', '5']
            
            result = {
                'sentence_type': 'GPGGA',
                'fix_status': GNSS_fix,
                'fix_quality': fix_quality,
                'latitude': lat,
                'latitude_dir': lat_dir,
                'longitude': lon,
                'longitude_dir': lon_dir,
                'satellites_tracked': satellites_tracked,
                'hdop': hdop,
                'altitude': altitude,
                'time_utc': time_utc
            }
            
            # Update last fix data
            self.last_fix_data.update(result)
            self.fix_status=GNSS_fix
            
            if self.DEBUG:
                print(line)
                print(f'GPGGA: Fix={GNSS_fix} Quality={fix_quality} Sats={satellites_tracked} '
                    f'HDOP={hdop} Alt={altitude}m')
                print(f'       Lat={lat} {lat_dir}, Lon={lon} {lon_dir}')
            else:
                print(f'GPGGA: Fix={GNSS_fix} Sats={satellites_tracked}')
            
            return result
            
        except (ValueError, IndexError) as e:
            if self.DEBUG:
                print(f"Error parsing GPGGA: {e}")
            return None
    
    def parse_gprmc(self, line: str) -> Optional[Dict[str, Any]]:
        """Enhanced GPRMC parser (your code here)"""
        fields = line.split(',')
        
        if len(fields) < 10:
            if self.DEBUG:
                print(f"Malformed GPRMC line: {line}")
            return None
        
        try:
            # Your enhanced GPRMC parsing code here
            time_utc = fields[1] if fields[1] else None
            status = fields[2] if fields[2] else 'V'
            lat = fields[3] if fields[3] else None
            lat_dir = fields[4] if fields[4] else None
            lon = fields[5] if fields[5] else None
            lon_dir = fields[6] if fields[6] else None
            speed_knots = float(fields[7]) if fields[7] else 0.0
            course_true = float(fields[8]) if fields[8] else None
            date_utc = fields[9] if fields[9] else None
            # Convert speed from knots to km/h
            speed_kmh = speed_knots * 1.852 if speed_knots else 0.0
            GNSS_fix = status == 'A'
            
            result = {
                'sentence_type': 'GPRMC',
                'fix_status': GNSS_fix,
                'status': status,
                'latitude': lat,
                'latitude_dir': lat_dir,
                'longitude': lon,
                'longitude_dir': lon_dir,
                'speed_knots': speed_knots,
                'speed_kmh': speed_kmh, 
                'course_true': course_true,
                'date_utc': date_utc,
                'time_utc': time_utc
            }
            
            self.last_fix_data.update(result)
            self.fix_status=GNSS_fix
            
            if self.DEBUG:
                print(line)
                print(f'GPRMC: Fix={GNSS_fix} Status={status} Lat={lat} {lat_dir}, Lon={lon} {lon_dir}')
                print(f'       Speed={speed_kmh:.1f}km/h Course={course_true}°'
                        f' Time: {date_utc} {time_utc} UTC')
            else:
                print(f'GPRMC: Fix={GNSS_fix} Speed={speed_kmh:.1f}km/h Course={course_true}°')
            
            return result
            
        except (ValueError, IndexError) as e:
            if self.DEBUG:
                print(f"Error parsing GPRMC: {e}")
            return None
    
    def parse_gpgsa(self, line: str) -> Optional[Dict[str, Any]]:
        """Enhanced GPGSA parser (your code here)"""
        fields = line.split(',')
        
        if len(fields) < 3:
            if self.DEBUG:
                print(f"Malformed GPGSA line: {line}")
            return None
        
        try:
            # Your enhanced GPGSA parsing code here
            mode = fields[1] if fields[1] else 'M'
            fix_type = fields[2] if fields[2] else '1'
            
            satellites_used = []
            for i in range(3, 15):
                if i < len(fields) and fields[i] and fields[i].strip():
                    satellites_used.append(fields[i])
            
            pdop = float(fields[15]) if len(fields) > 15 and fields[15] else None
            hdop = float(fields[16]) if len(fields) > 16 and fields[16] else None
            vdop = float(fields[17]) if len(fields) > 17 and fields[17] else None
            
            GNSS_fix = fix_type in ['2', '3']
            
            result = {
                'sentence_type': 'GPGSA',
                'fix_status': GNSS_fix,
                'fix_type': fix_type,
                'mode': mode,
                'satellites_used': satellites_used,
                'satellites_count': len(satellites_used),
                'pdop': pdop,
                'hdop': hdop,
                'vdop': vdop
            }
            
            # self.fix_quality.update(fix_type)
            self.last_fix_data.update(result)
            self.fix_status=GNSS_fix
            
            if self.DEBUG:
                print(line)
            else:
                print(f'GPGSA: Fix={GNSS_fix} Type={fix_type} Sats={len(satellites_used)}')
            
            return result
            
        except (ValueError, IndexError) as e:
            if self.DEBUG:
                print(f"Error parsing GPGSA: {e}")
            return None
    
    def parse_gpgsv(self, line: str) -> Optional[Dict[str, Any]]:
        """Enhanced GPGSV parser (your code here)"""
        fields = line.split(',')
        
        if len(fields) < 4:
            if self.DEBUG:
                print(f"Malformed GPGSV line: {line}")
            return None
        
        try:
            # Your enhanced GPGSV parsing code here
            total_messages = int(fields[1]) if fields[1] else 0
            message_number = int(fields[2]) if fields[2] else 0
            total_satellites = int(fields[3]) if fields[3] else 0
            
            satellites = []
            for i in range(4, len(fields), 4):
                if i + 3 < len(fields):
                    prn = fields[i] if fields[i] else None
                    elevation = int(fields[i+1]) if fields[i+1] else None
                    azimuth = int(fields[i+2]) if fields[i+2] else None
                    snr = int(fields[i+3]) if fields[i+3] else None
                    
                    # Only add if we have at least PRN number
                    if prn:
                        satellites.append({
                            'prn': prn,
                            'elevation': elevation,
                            'azimuth': azimuth,
                            'snr': snr
                        })
            
            result = {
                'sentence_type': 'GPGSV',
                'total_messages': total_messages,
                'message_number': message_number,
                'total_satellites': total_satellites,
                'satellites': satellites,
                'satellites_in_message': len(satellites)
            }
            
            # Update satellites in view, SNR etc only logged
            self.satellites_in_view = satellites
            
            if self.DEBUG:
                print(line)
                print(f'GPGSV: Message {message_number}/{total_messages}, '
                    f'Total Sats: {total_satellites}, '
                    f'Sats in msg: {len(satellites)}')
                # Print satellite details
                for sat in satellites:
                    print(f'  PRN {sat["prn"]}: Elev={sat["elevation"]}°, '
                            f'Azimuth={sat["azimuth"]}°, SNR={sat["snr"]}')
            else:
                print(f'GPGSV: Msg {message_number}/{total_messages}, Sats: {total_satellites}')
            
            return result
            
        except (ValueError, IndexError) as e:
            if self.DEBUG:
                print(f"Error parsing GPGSV: {e}")
            return None
    
    def get_position(self) -> Optional[Dict[str, Any]]:
        """Get the latest position data"""
        return {k: v for k, v in self.last_fix_data.items() 
                if k in ['latitude', 'longitude', 'latitude_dir', 'longitude_dir', 'altitude']}
    
    def get_navigation_data(self) -> Optional[Dict[str, Any]]:
        """Get the latest navigation data"""
        return {k: v for k, v in self.last_fix_data.items() 
                if k in ['speed_knots', 'speed_kmh', 'course_true', 'date_utc', 'time_utc']}
    
    def get_fix_quality(self) -> Optional[Dict[str, Any]]:
        """Get the latest fix quality data"""
        return self.fix_quality.copy()
    
    def has_3d_fix(self) -> bool:
        """Check if we have a 3D fix"""
        return self.fix_quality.get('fix_type') == '3'
    
    def get_satellite_info(self) -> Dict[str, Any]:
        """Get satellite information"""
        return {
            'satellites_in_view': self.satellites_in_view,
            'satellites_used': self.fix_quality.get('satellites_used', []),
            'total_satellites': len(self.satellites_in_view),
            'satellites_used_count': self.fix_quality.get('satellites_count', 0)
        }
    # Read continuously from serial port and parse NMEA sentences, up to 10 minutes or timeout
    def keep_reading_nmea(self, port='COM24', baudrate=115200, timeout=10*60) -> Optional[Dict[str, Any]]:
        fix_number = 0
        with serial.Serial(port, baudrate) as ser:
            try:
                start_time = time.time()
                while  time.time() - start_time < timeout:
                    if ser.in_waiting:
                        line = ser.readline().decode('utf-8', errors='ignore').strip()
                        if line:
                            # Check for NgitMEA sentence types
                            print(line)
                            result = self.parse_nmea_sentence(line)
                            if result and self.fix_status:
                                logging.debug("Good GPS fix found.")
                                fix_number += 1
                                if fix_number >= 2 and self.fix_status:
                                    return result
                            else:
                                logging.debug("No good GPS fix found.")
                    else:
                        time.sleep(1) # wait a sec
                        pass  # check again?
                logging.warning("GPS timeout after 10 minutes")
                return None
            except KeyboardInterrupt:
                logging.warning("Stopping...")
            finally:
                pass  # Serial port is closed automatically by the context manager
            
if __name__ == "__main__":
    # test_data: Contains valid NMEA sentences with good GPS fixes for positive testing
    test_data = [
        "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47",
        "$GPRMC,123520,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A",
        "$GPGSA,A,3,04,05,,09,12,,,,,1.8,1.0,1.5*33",
        "$GPGSV,2,1,08,01,40,083,41,02,17,273,,03,13,123,,04,07,303,*76",
        "$GPGSV,3,1,11,03,03,111,00,04,15,270,00,06,01,010,00,13,06,292,00*74"
    ]
    nmea_sentences = [
        "$GPGGA,172814.0,3723.46587704,N,12202.26957864,W,2,6,1.2,18.893,M,-25.669,M,2.0,0031*4F",
        "$GPRMC,172814.0,A,3723.46587704,N,12202.26957864,W,000.5,054.7,191194,020.3,E*68",
        "$GPGSA,A,3,23,29,07,08,09,18,26,28,,,,,1.2,1.0,1.5*38"
    ]
    # bad_test_data: Contains NMEA sentences with no valid GPS fix for negative testing
    bad_test_data = [
        "$GPGGA,123519,4807.038,N,01131.000,E,0,00,0.0,545.4,M,46.9,M,,*48",
        "$GPRMC,123520,V,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6B",
        "$GPGSA,A,1,,,,,,,,,,,,,,,*1E"
    ]
    # really_bad_data: Contains malformed or incomplete NMEA sentences for robustness testing
    really_bad_data = [
        "$GPGGA,,,,,,0,,,,,,,,*66",
        "$GPRMC,,V,,,,,,,,,,N,V*29",
        "$GPGSA,A,1,,,,,,,,,,,,,,,,*32"
    ]
    
    # Set to True to use offline test data; set to False to read live NMEA data from serial port
    OFFLINE = False
    # Create GPS parser instance
    gps = GpsParser(debug=True)

    if OFFLINE:
        # Example usage with serial data
        for line in really_bad_data:
            if line:
                # Parse the NMEA sentence
                result = gps.parse_nmea_sentence(line)
                
                # Check if we have a good fix
                if gps.has_good_fix(line):
                    print("✓ Good GPS fix acquired!")
                    position = gps.get_position()
                    nav_data = gps.get_navigation_data()
                    print(f"Position: {position}")
                    print(f"Navigation: {nav_data}")
        # Or process individual sentences
        # for sentence in nmea_sentences:
        #     gps.parse_nmea_sentence(sentence)
    else:
        # Read live NMEA data from serial port
        gpsInfo = gps.keep_reading_nmea(port='COM24', baudrate=115200)
        # After reading, print final status
        print("Final GPS Info:", gpsInfo)
    
    # print("Final fix quality:", gps.get_fix_quality())
    # print("Final position:", gps.get_position())
    # print("Satellite info:", gps.get_satellite_info())