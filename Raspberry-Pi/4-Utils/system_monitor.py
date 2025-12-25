#!/usr/bin/env python3
"""
NEXUS WiFi Scanner - System Monitor
Monitor Raspberry Pi health during scanning
CPU, memory, temperature, disk usage
"""

import psutil
import time
import subprocess
from datetime import datetime
from pathlib import Path

class SystemMonitor:
    """Monitor Raspberry Pi system resources"""
    
    def __init__(self):
        self.log_dir = Path("/var/log/nexus-scanner")
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / "system_monitor.log"
        self.alert_threshold = {
            'cpu_percent': 85,
            'memory_percent': 80,
            'temperature': 80,
            'disk_percent': 90,
        }
    
    def get_cpu_info(self):
        """Get CPU usage information"""
        return {
            'percent': psutil.cpu_percent(interval=1),
            'count': psutil.cpu_count(),
            'freq': psutil.cpu_freq().current if psutil.cpu_freq() else 0,
        }
    
    def get_memory_info(self):
        """Get memory usage information"""
        mem = psutil.virtual_memory()
        return {
            'percent': mem.percent,
            'used': mem.used >> 20,  # Convert to MB
            'total': mem.total >> 20,
            'available': mem.available >> 20,
        }
    
    def get_temperature(self):
        """Get CPU temperature"""
        try:
            temps = psutil.sensors_temperatures()
            if 'cpu_thermal' in temps:
                return temps['cpu_thermal'][0].current
            elif 'coretemp' in temps:
                return temps['coretemp'][0].current
        except:
            pass
        
        # Fallback: read from vcgencmd if available
        try:
            result = subprocess.run(
                ["vcgencmd", "measure_temp"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                import re
                match = re.search(r'temp=([\d.]+)', result.stdout)
                if match:
                    return float(match.group(1))
        except:
            pass
        
        return None
    
    def get_disk_info(self):
        """Get disk usage information"""
        disk = psutil.disk_usage('/')
        return {
            'percent': disk.percent,
            'used': disk.used >> 30,  # Convert to GB
            'total': disk.total >> 30,
            'free': disk.free >> 30,
        }
    
    def get_network_info(self):
        """Get network interface information"""
        interfaces = {}
        try:
            stats = psutil.net_if_stats()
            for iface, stat in stats.items():
                interfaces[iface] = {
                    'isup': stat.isup,
                    'speed': stat.speed,
                    'mtu': stat.mtu,
                }
        except:
            pass
        
        return interfaces
    
    def get_process_info(self):
        """Get top processes by CPU/memory"""
        processes = {
            'by_cpu': [],
            'by_memory': [],
        }
        
        try:
            # Top 5 by CPU
            cpu_procs = sorted(
                psutil.process_iter(['pid', 'name', 'cpu_percent']),
                key=lambda x: x.info['cpu_percent'] or 0,
                reverse=True
            )[:5]
            
            for proc in cpu_procs:
                try:
                    processes['by_cpu'].append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'cpu': proc.info['cpu_percent'],
                    })
                except:
                    continue
            
            # Top 5 by memory
            mem_procs = sorted(
                psutil.process_iter(['pid', 'name', 'memory_percent']),
                key=lambda x: x.info['memory_percent'] or 0,
                reverse=True
            )[:5]
            
            for proc in mem_procs:
                try:
                    processes['by_memory'].append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'memory': proc.info['memory_percent'],
                    })
                except:
                    continue
        except:
            pass
        
        return processes
    
    def check_alerts(self, status):
        """Check for system alerts"""
        alerts = []
        
        if status['cpu']['percent'] > self.alert_threshold['cpu_percent']:
            alerts.append(f"⚠️ HIGH CPU: {status['cpu']['percent']:.1f}%")
        
        if status['memory']['percent'] > self.alert_threshold['memory_percent']:
            alerts.append(f"⚠️ HIGH MEMORY: {status['memory']['percent']:.1f}%")
        
        if status['temperature'] and status['temperature'] > self.alert_threshold['temperature']:
            alerts.append(f"🔥 HIGH TEMP: {status['temperature']:.1f}°C")
        
        if status['disk']['percent'] > self.alert_threshold['disk_percent']:
            alerts.append(f"💾 DISK FULL: {status['disk']['percent']:.1f}%")
        
        return alerts
    
    def format_status(self):
        """Format current system status"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'cpu': self.get_cpu_info(),
            'memory': self.get_memory_info(),
            'temperature': self.get_temperature(),
            'disk': self.get_disk_info(),
            'network': self.get_network_info(),
            'processes': self.get_process_info(),
        }
        
        status['alerts'] = self.check_alerts(status)
        return status
    
    def print_status(self):
        """Print formatted status"""
        status = self.format_status()
        
        print("\n" + "="*60)
        print(f"⚡ NEXUS System Monitor - {status['timestamp']}")
        print("="*60)
        
        # CPU
        print(f"\n💻 CPU Usage: {status['cpu']['percent']:.1f}%")
        print(f"   Cores: {status['cpu']['count']}")
        print(f"   Frequency: {status['cpu']['freq']:.0f} MHz")
        
        # Memory
        print(f"\n🧠 Memory Usage: {status['memory']['percent']:.1f}%")
        print(f"   Used: {status['memory']['used']}MB / {status['memory']['total']}MB")
        print(f"   Available: {status['memory']['available']}MB")
        
        # Temperature
        if status['temperature']:
            print(f"\n🌡️ Temperature: {status['temperature']:.1f}°C")
        
        # Disk
        print(f"\n💾 Disk Usage: {status['disk']['percent']:.1f}%")
        print(f"   Used: {status['disk']['used']}GB / {status['disk']['total']}GB")
        print(f"   Free: {status['disk']['free']}GB")
        
        # Network
        if status['network']:
            print(f"\n🌐 Network Interfaces:")
            for iface, info in status['network'].items():
                status_str = "UP" if info['isup'] else "DOWN"
                print(f"   {iface}: {status_str} (Speed: {info['speed']}Mbps)")
        
        # Top processes
        print(f"\n⚙️ Top Processes by CPU:")
        for proc in status['processes']['by_cpu'][:3]:
            print(f"   {proc['name']} (PID {proc['pid']}): {proc['cpu']:.1f}%")
        
        print(f"\n📊 Top Processes by Memory:")
        for proc in status['processes']['by_memory'][:3]:
            print(f"   {proc['name']} (PID {proc['pid']}): {proc['memory']:.1f}%")
        
        # Alerts
        if status['alerts']:
            print(f"\n🚨 ALERTS:")
            for alert in status['alerts']:
                print(f"   {alert}")
        else:
            print(f"\n✅ All systems normal")
        
        print("="*60 + "\n")
    
    def continuous_monitor(self, interval=5, duration=None):
        """Continuously monitor system"""
        print(f"\n📊 Continuous Monitoring (interval: {interval}s)")
        print("Press Ctrl+C to stop")
        
        start_time = time.time()
        
        try:
            while True:
                self.print_status()
                
                if duration and (time.time() - start_time) > duration:
                    break
                
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n⏹️ Monitoring stopped")

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="NEXUS System Monitor")
    parser.add_argument("--once", action="store_true", help="Show status once and exit")
    parser.add_argument("--interval", type=int, default=5, help="Update interval in seconds")
    parser.add_argument("--duration", type=int, help="Monitor duration in seconds")
    
    args = parser.parse_args()
    
    monitor = SystemMonitor()
    
    if args.once:
        monitor.print_status()
    else:
        monitor.continuous_monitor(interval=args.interval, duration=args.duration)

if __name__ == "__main__":
    main()
