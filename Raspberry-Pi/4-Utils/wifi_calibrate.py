#!/usr/bin/env python3
"""
NEXUS WiFi Scanner - WiFi Calibration Tool
Optimize scanning range and signal processing for your location
Useful for outdoor portable scanning on Raspberry Pi
"""

import subprocess
import math
import time
from datetime import datetime
from pathlib import Path

class WiFiCalibration:
    """Calibrate WiFi scanning for local environment"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".config/nexus-scanner"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.calibration_file = self.config_dir / "wifi_calibration.conf"
        self.results = {}
    
    def check_wifi_adapter(self):
        """Verify WiFi adapter capabilities"""
        print("🔍 Checking WiFi Adapter...")
        print("=" * 50)
        
        try:
            # Check for WiFi interfaces
            result = subprocess.run(
                ["iwconfig"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if "No such device" in result.stderr:
                print("❌ No WiFi adapter found!")
                return False
            
            print("✅ WiFi Adapter detected:")
            for line in result.stdout.split('\n')[:20]:
                if line.strip():
                    print(f"  {line}")
            
            return True
        except Exception as e:
            print(f"❌ Error checking adapter: {e}")
            return False
    
    def measure_signal_strength(self, duration=30):
        """Measure signal strength at current location"""
        print(f"\n📊 Measuring Signal Strength ({duration}s)...")
        print("=" * 50)
        
        signal_readings = []
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                try:
                    result = subprocess.run(
                        ["sudo", "iwlist", "wlan0", "scan"],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    # Parse signal levels
                    import re
                    signals = re.findall(r'Signal level[=:](-\d+)', result.stdout)
                    if signals:
                        avg_signal = sum(int(s) for s in signals) / len(signals)
                        signal_readings.append(avg_signal)
                        print(f"  Sample {len(signal_readings)}: {avg_signal:.1f} dBm")
                    
                    time.sleep(2)
                except:
                    continue
        except KeyboardInterrupt:
            print("\n⏸️ Measurement interrupted by user")
        
        if signal_readings:
            avg = sum(signal_readings) / len(signal_readings)
            min_sig = min(signal_readings)
            max_sig = max(signal_readings)
            
            print(f"\n✅ Signal Analysis:")
            print(f"  Average: {avg:.1f} dBm")
            print(f"  Min: {min_sig:.1f} dBm")
            print(f"  Max: {max_sig:.1f} dBm")
            print(f"  Samples: {len(signal_readings)}")
            
            self.results['signal_strength'] = {
                'average': avg,
                'min': min_sig,
                'max': max_sig,
                'samples': len(signal_readings)
            }
            return True
        
        return False
    
    def estimate_range(self):
        """Estimate WiFi scanning range at current location"""
        print("\n📏 Estimating Scanning Range...")
        print("=" * 50)
        
        if 'signal_strength' not in self.results:
            print("❌ Need signal strength data first")
            return False
        
        # Use Friis path loss model
        avg_signal = self.results['signal_strength']['average']
        
        # Reference: -30 dBm at 1 meter
        path_loss = avg_signal - (-30)
        
        # Frequency: 2.4 GHz for 802.11b/g/n
        freq_mhz = 2400
        wavelength = 300 / freq_mhz  # meters
        
        # Range estimate in meters
        range_meters = 10 ** ((27.55 - 20 * math.log10(freq_mhz) + path_loss) / 20)
        
        print(f"✅ Estimated Range: {range_meters:.1f} meters ({range_meters*3.28:.1f} feet)")
        print(f"  At signal: {avg_signal:.1f} dBm")
        
        self.results['estimated_range'] = range_meters
        return True
    
    def test_channel_interference(self):
        """Test for channel interference"""
        print("\n🔊 Testing Channel Interference...")
        print("=" * 50)
        
        try:
            result = subprocess.run(
                ["sudo", "iwlist", "wlan0", "scan"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Count networks per channel
            import re
            channels = re.findall(r'Frequency[=:]([\d.]+)', result.stdout)
            
            if channels:
                from collections import Counter
                channel_counts = Counter(channels)
                
                print("✅ Channel Usage:")
                for channel, count in sorted(channel_counts.items()):
                    print(f"  Frequency {channel} GHz: {count} networks")
                
                self.results['channel_usage'] = dict(channel_counts)
                return True
        except Exception as e:
            print(f"❌ Channel test error: {e}")
        
        return False
    
    def optimize_scan_parameters(self):
        """Calculate optimal scan parameters"""
        print("\n⚙️ Optimizing Scan Parameters...")
        print("=" * 50)
        
        config = {
            "timestamp": datetime.now().isoformat(),
            "adapter": "wlan0",
        }
        
        if 'estimated_range' in self.results:
            # Adjust scan frequency based on range
            range_m = self.results['estimated_range']
            
            if range_m < 20:
                config['scan_interval'] = 10  # Frequent scans for weak signal
                config['update_frequency'] = 5
                print("  → Weak signal: Frequent scanning enabled")
            elif range_m < 50:
                config['scan_interval'] = 30
                config['update_frequency'] = 10
                print("  → Medium range: Standard scanning")
            else:
                config['scan_interval'] = 60
                config['update_frequency'] = 20
                print("  → Good range: Conservative scanning")
        
        if 'channel_usage' in self.results:
            # Find least crowded channels
            usage = self.results['channel_usage']
            least_used = min(usage.items(), key=lambda x: x[1])
            config['preferred_channel'] = least_used[0]
            print(f"  → Preferred channel: {least_used[0]} GHz (least crowded)")
        
        # Default parameters
        config.update({
            'animation_fps': 10,  # Reduced for Pi 3
            'max_networks': 50,
            'signal_filter': -80,  # Only show networks above -80 dBm
            'threat_detection': True,
        })
        
        print("\n📋 Recommended Configuration:")
        for key, value in config.items():
            if key != 'timestamp':
                print(f"  {key}: {value}")
        
        self.results['config'] = config
        return True
    
    def save_calibration(self):
        """Save calibration results"""
        print("\n💾 Saving Calibration...")
        print("=" * 50)
        
        try:
            with open(self.calibration_file, 'w') as f:
                f.write(f"# NEXUS WiFi Calibration\n")
                f.write(f"# Generated: {datetime.now().isoformat()}\n\n")
                
                for section, data in self.results.items():
                    f.write(f"[{section}]\n")
                    if isinstance(data, dict):
                        for key, value in data.items():
                            f.write(f"{key}={value}\n")
                    f.write("\n")
            
            print(f"✅ Calibration saved to: {self.calibration_file}")
            return True
        except Exception as e:
            print(f"❌ Save error: {e}")
            return False
    
    def run_full_calibration(self):
        """Run complete calibration"""
        print("\n" + "="*50)
        print("⚡ NEXUS WiFi Calibration Tool")
        print("="*50)
        
        print("\n📝 This tool will:")
        print("  1. Check your WiFi adapter")
        print("  2. Measure signal strength")
        print("  3. Estimate scanning range")
        print("  4. Analyze channel interference")
        print("  5. Optimize scan parameters")
        
        input("\nPress ENTER to start calibration...")
        
        # Run calibration steps
        if not self.check_wifi_adapter():
            print("\n❌ Calibration failed: No WiFi adapter")
            return False
        
        print("\n📡 Please ensure WiFi is enabled on your device")
        input("Press ENTER when ready...")
        
        if not self.measure_signal_strength(duration=30):
            print("\n❌ Could not measure signal strength")
            return False
        
        if not self.estimate_range():
            print("\n⚠️ Could not estimate range")
        
        if not self.test_channel_interference():
            print("\n⚠️ Could not test channels")
        
        self.optimize_scan_parameters()
        
        if self.save_calibration():
            print("\n" + "="*50)
            print("✅ Calibration Complete!")
            print("="*50)
            print("\nYour WiFi scanner is now optimized for this location.")
            print("Restart the NEXUS application to apply settings.")
            return True
        
        return False

def main():
    """Main entry point"""
    calibrator = WiFiCalibration()
    calibrator.run_full_calibration()

if __name__ == "__main__":
    main()
