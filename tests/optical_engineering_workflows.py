#!/usr/bin/env python3
"""
Optical Engineering Workflow Tests
Comprehensive test scenarios for real optical engineering use cases
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
from datetime import datetime, timedelta
import os

class OpticalEngineeringWorkflowTests:
    """Test scenarios for optical engineering workflows"""
    
    def __init__(self):
        self.test_data_dir = "data/testing/optical_workflows"
        os.makedirs(self.test_data_dir, exist_ok=True)
        
    def create_spectrum_analyzer_workflow_data(self) -> pd.DataFrame:
        """Create realistic spectrum analyzer test data"""
        
        # Generate realistic frequency sweep data
        frequencies = np.linspace(100e6, 6e9, 1000)  # 100 MHz to 6 GHz
        
        # Simulate realistic spectrum with noise, harmonics, and spurious signals
        np.random.seed(42)
        
        # Main signal with frequency-dependent attenuation
        main_signal = -20 - 0.1 * (frequencies / 1e9) + 10 * np.sin(2 * np.pi * frequencies / 1e9)
        
        # Add harmonics
        harmonics = []
        for harmonic in [2, 3, 5]:
            harmonic_freq = frequencies / harmonic
            harmonic_signal = main_signal - 20 - 10 * np.log10(harmonic)
            harmonics.append(harmonic_signal)
        
        # Add noise floor
        noise_floor = -80 + 5 * np.random.normal(0, 1, len(frequencies))
        
        # Combine signals
        total_power = np.maximum.reduce([main_signal] + harmonics + [noise_floor])
        
        # Create additional measurements
        snr = total_power - noise_floor
        phase_noise = -120 + 10 * np.random.normal(0, 1, len(frequencies))
        
        # Create DataFrame
        data = pd.DataFrame({
            'frequency_hz': frequencies,
            'frequency_ghz': frequencies / 1e9,
            'power_dbm': total_power,
            'noise_floor_dbm': noise_floor,
            'snr_db': snr,
            'phase_noise_dbc_hz': phase_noise,
            'harmonic_2_dbm': harmonics[0] if len(harmonics) > 0 else np.nan,
            'harmonic_3_dbm': harmonics[1] if len(harmonics) > 1 else np.nan,
            'harmonic_5_dbm': harmonics[2] if len(harmonics) > 2 else np.nan,
            'measurement_time': datetime.now().isoformat(),
            'instrument_settings': 'RBW=100kHz, VBW=10kHz, Span=5.9GHz'
        })
        
        return data
    
    def create_oscilloscope_workflow_data(self) -> pd.DataFrame:
        """Create realistic oscilloscope test data"""
        
        # Time domain data
        time = np.linspace(0, 1e-6, 10000)  # 1 microsecond sweep
        
        # Generate realistic optical pulse train
        pulse_frequency = 1e6  # 1 MHz
        pulse_width = 100e-9  # 100 ns pulses
        
        # Create pulse train with jitter and amplitude variation
        np.random.seed(42)
        
        # Ideal pulse train
        ideal_pulses = np.zeros_like(time)
        for i in range(int(time[-1] * pulse_frequency)):
            pulse_start = i / pulse_frequency
            pulse_end = pulse_start + pulse_width
            mask = (time >= pulse_start) & (time < pulse_end)
            ideal_pulses[mask] = 1.0
        
        # Add realistic effects
        jitter = 1e-9 * np.random.normal(0, 1, len(time))  # 1 ns jitter
        amplitude_noise = 0.05 * np.random.normal(0, 1, len(time))
        baseline_drift = 0.1 * np.sin(2 * np.pi * time / (time[-1] / 10))
        
        # Apply effects
        voltage = ideal_pulses + amplitude_noise + baseline_drift
        
        # Add trigger information
        trigger_level = 0.5
        trigger_events = np.where(np.diff(np.sign(voltage - trigger_level)) > 0)[0]
        
        # Calculate measurements
        rise_time = 10e-9  # 10 ns typical
        fall_time = 15e-9  # 15 ns typical
        pulse_amplitude = np.max(voltage) - np.min(voltage)
        
        # Create DataFrame
        data = pd.DataFrame({
            'time_s': time,
            'time_ns': time * 1e9,
            'voltage_v': voltage,
            'trigger_level_v': trigger_level,
            'pulse_amplitude_v': pulse_amplitude,
            'rise_time_ns': rise_time,
            'fall_time_ns': fall_time,
            'pulse_frequency_hz': pulse_frequency,
            'pulse_width_ns': pulse_width * 1e9,
            'jitter_ns': np.std(jitter) * 1e9,
            'measurement_time': datetime.now().isoformat(),
            'oscilloscope_settings': '1V/div, 100ns/div, 1GHz BW'
        })
        
        return data
    
    def create_optical_measurements_workflow_data(self) -> pd.DataFrame:
        """Create realistic optical measurement test data"""
        
        # Generate wavelength sweep data
        wavelengths = np.linspace(1520, 1580, 200)  # C-band wavelengths
        
        # Simulate realistic optical characteristics
        np.random.seed(42)
        
        # Insertion loss (typical for optical components)
        insertion_loss = 2.0 + 0.1 * (wavelengths - 1550) + 0.05 * np.random.normal(0, 1, len(wavelengths))
        
        # Return loss
        return_loss = -40 - 0.2 * (wavelengths - 1550) + 2 * np.random.normal(0, 1, len(wavelengths))
        
        # Polarization dependent loss
        pdl = 0.1 + 0.02 * np.sin(2 * np.pi * wavelengths / 10) + 0.01 * np.random.normal(0, 1, len(wavelengths))
        
        # Group delay
        group_delay = 100 + 5 * (wavelengths - 1550) + 2 * np.random.normal(0, 1, len(wavelengths))
        
        # Chromatic dispersion
        chromatic_dispersion = 17 + 0.1 * (wavelengths - 1550) + 0.5 * np.random.normal(0, 1, len(wavelengths))
        
        # Create DataFrame
        data = pd.DataFrame({
            'wavelength_nm': wavelengths,
            'frequency_thz': 299792458 / (wavelengths * 1e-9) / 1e12,  # Convert to THz
            'insertion_loss_db': insertion_loss,
            'return_loss_db': return_loss,
            'polarization_dependent_loss_db': pdl,
            'group_delay_ps': group_delay,
            'chromatic_dispersion_ps_nm_km': chromatic_dispersion,
            'temperature_c': 25 + 0.1 * np.random.normal(0, 1, len(wavelengths)),
            'humidity_percent': 45 + 2 * np.random.normal(0, 1, len(wavelengths)),
            'measurement_time': datetime.now().isoformat(),
            'instrument_settings': 'OSA, 0.01nm resolution, 100 averages'
        })
        
        return data
    
    def create_laser_characterization_workflow_data(self) -> pd.DataFrame:
        """Create realistic laser characterization test data"""
        
        # Current sweep data
        current = np.linspace(0, 100, 100)  # 0-100 mA
        
        # Simulate realistic laser characteristics
        np.random.seed(42)
        
        # Threshold current
        threshold_current = 20  # mA
        
        # Power-current characteristics
        power = np.maximum(0, 0.5 * (current - threshold_current) + 0.1 * np.random.normal(0, 1, len(current)))
        
        # Wavelength vs current
        wavelength = 1550 + 0.1 * (current - threshold_current) + 0.01 * np.random.normal(0, 1, len(current))
        
        # Spectral width (FWHM)
        spectral_width = 0.1 + 0.05 * np.sqrt(current) + 0.01 * np.random.normal(0, 1, len(current))
        
        # Side mode suppression ratio
        smsr = 40 + 2 * np.log10(current) + 1 * np.random.normal(0, 1, len(current))
        
        # Temperature characteristics
        temperature = 25 + 0.1 * current + 0.5 * np.random.normal(0, 1, len(current))
        
        # Create DataFrame
        data = pd.DataFrame({
            'current_ma': current,
            'optical_power_mw': power,
            'wavelength_nm': wavelength,
            'spectral_width_nm': spectral_width,
            'side_mode_suppression_ratio_db': smsr,
            'temperature_c': temperature,
            'efficiency_mw_ma': power / current,
            'measurement_time': datetime.now().isoformat(),
            'laser_settings': 'CW mode, 25°C, 10min warmup'
        })
        
        return data
    
    def create_fiber_optic_test_workflow_data(self) -> pd.DataFrame:
        """Create realistic fiber optic test data"""
        
        # Distance measurements (OTDR-like data)
        distances = np.linspace(0, 50, 1000)  # 0-50 km
        
        # Simulate realistic fiber characteristics
        np.random.seed(42)
        
        # Fiber attenuation
        attenuation_coefficient = 0.2  # dB/km at 1550nm
        fiber_loss = attenuation_coefficient * distances
        
        # Add connector losses at specific points
        connector_losses = np.zeros_like(distances)
        connector_positions = [5, 15, 25, 35, 45]  # km
        for pos in connector_positions:
            idx = np.argmin(np.abs(distances - pos))
            connector_losses[idx] = 0.5 + 0.1 * np.random.normal(0, 1)
        
        # Add splice losses
        splice_losses = np.zeros_like(distances)
        splice_positions = [10, 20, 30, 40]  # km
        for pos in splice_positions:
            idx = np.argmin(np.abs(distances - pos))
            splice_losses[idx] = 0.1 + 0.02 * np.random.normal(0, 1)
        
        # Total loss
        total_loss = fiber_loss + connector_losses + splice_losses
        
        # Backscatter power (OTDR signal)
        backscatter_power = -40 - total_loss + 2 * np.random.normal(0, 1, len(distances))
        
        # Create DataFrame
        data = pd.DataFrame({
            'distance_km': distances,
            'fiber_loss_db': fiber_loss,
            'connector_loss_db': connector_losses,
            'splice_loss_db': splice_losses,
            'total_loss_db': total_loss,
            'backscatter_power_dbm': backscatter_power,
            'reflection_events': (connector_losses > 0.3).astype(int),
            'measurement_time': datetime.now().isoformat(),
            'test_settings': 'OTDR, 1550nm, 10ns pulse, 1000 averages'
        })
        
        return data
    
    def create_optical_network_workflow_data(self) -> pd.DataFrame:
        """Create realistic optical network monitoring data"""
        
        # Time series data (24 hours)
        time_points = pd.date_range(start=datetime.now(), periods=1440, freq='1min')  # 24 hours
        
        # Simulate realistic network parameters
        np.random.seed(42)
        
        # Channel power levels (typical for DWDM system)
        num_channels = 40
        channel_powers = []
        
        for ch in range(num_channels):
            # Each channel has slight power variations
            base_power = -5 + 0.1 * np.random.normal(0, 1)  # dBm
            daily_variation = 0.5 * np.sin(2 * np.pi * np.arange(len(time_points)) / 1440)
            noise = 0.2 * np.random.normal(0, 1, len(time_points))
            
            channel_power = base_power + daily_variation + noise
            channel_powers.append(channel_power)
        
        # Network performance metrics
        ber = 1e-12 + 1e-13 * np.random.exponential(1, len(time_points))  # Bit error rate
        osnr = 25 + 2 * np.sin(2 * np.pi * np.arange(len(time_points)) / 720) + 0.5 * np.random.normal(0, 1, len(time_points))  # Optical SNR
        
        # Network utilization
        utilization = 60 + 20 * np.sin(2 * np.pi * np.arange(len(time_points)) / 1440) + 5 * np.random.normal(0, 1, len(time_points))
        utilization = np.clip(utilization, 0, 100)
        
        # Temperature and humidity
        temperature = 22 + 2 * np.sin(2 * np.pi * np.arange(len(time_points)) / 1440) + 0.5 * np.random.normal(0, 1, len(time_points))
        humidity = 45 + 5 * np.sin(2 * np.pi * np.arange(len(time_points)) / 1440) + 2 * np.random.normal(0, 1, len(time_points))
        
        # Create DataFrame
        data = pd.DataFrame({
            'timestamp': time_points,
            'hour': time_points.hour,
            'minute': time_points.minute,
            'average_channel_power_dbm': np.mean(channel_powers, axis=0),
            'min_channel_power_dbm': np.min(channel_powers, axis=0),
            'max_channel_power_dbm': np.max(channel_powers, axis=0),
            'channel_power_variation_db': np.std(channel_powers, axis=0),
            'bit_error_rate': ber,
            'optical_snr_db': osnr,
            'network_utilization_percent': utilization,
            'temperature_c': temperature,
            'humidity_percent': humidity,
            'alarm_count': np.random.poisson(0.1, len(time_points))
        })
        
        return data
    
    def create_test_dataset(self, workflow_type: str) -> pd.DataFrame:
        """Create test dataset for specific workflow"""
        
        workflow_creators = {
            'spectrum_analyzer': self.create_spectrum_analyzer_workflow_data,
            'oscilloscope': self.create_oscilloscope_workflow_data,
            'optical_measurements': self.create_optical_measurements_workflow_data,
            'laser_characterization': self.create_laser_characterization_workflow_data,
            'fiber_optic_test': self.create_fiber_optic_test_workflow_data,
            'optical_network': self.create_optical_network_workflow_data
        }
        
        if workflow_type not in workflow_creators:
            raise ValueError(f"Unknown workflow type: {workflow_type}")
        
        # Create data
        data = workflow_creators[workflow_type]()
        
        # Save to file
        filename = f"{workflow_type}_workflow_test.csv"
        filepath = os.path.join(self.test_data_dir, filename)
        data.to_csv(filepath, index=False)
        
        print(f"✅ Created {workflow_type} test data: {data.shape}")
        print(f"📁 Saved to: {filepath}")
        
        return data
    
    def create_all_test_datasets(self):
        """Create all test datasets"""
        
        workflows = [
            'spectrum_analyzer',
            'oscilloscope', 
            'optical_measurements',
            'laser_characterization',
            'fiber_optic_test',
            'optical_network'
        ]
        
        datasets = {}
        
        for workflow in workflows:
            try:
                data = self.create_test_dataset(workflow)
                datasets[workflow] = data
            except Exception as e:
                print(f"❌ Failed to create {workflow} dataset: {e}")
        
        return datasets
    
    def get_workflow_test_scenarios(self) -> Dict[str, List[str]]:
        """Get test scenarios for each workflow type"""
        
        scenarios = {
            'spectrum_analyzer': [
                "Analyze frequency response and identify harmonics",
                "Create power vs frequency plot with noise floor",
                "Generate spectrum analyzer dashboard with filtering",
                "Export analysis results for report",
                "Compare multiple measurements over time"
            ],
            'oscilloscope': [
                "Analyze pulse characteristics and timing",
                "Create time domain visualization with measurements",
                "Generate oscilloscope dashboard with trigger controls",
                "Measure rise time, fall time, and pulse width",
                "Analyze jitter and amplitude stability"
            ],
            'optical_measurements': [
                "Analyze wavelength-dependent insertion loss",
                "Create optical parameter plots vs wavelength",
                "Generate optical measurement dashboard",
                "Compare PDL and return loss characteristics",
                "Export optical test results"
            ],
            'laser_characterization': [
                "Analyze laser power vs current characteristics",
                "Create laser performance dashboard",
                "Measure threshold current and efficiency",
                "Analyze wavelength stability vs current",
                "Generate laser test report"
            ],
            'fiber_optic_test': [
                "Analyze fiber loss vs distance (OTDR data)",
                "Create fiber test dashboard with event detection",
                "Identify connector and splice losses",
                "Generate fiber test report",
                "Compare multiple fiber measurements"
            ],
            'optical_network': [
                "Monitor network performance over time",
                "Create network monitoring dashboard",
                "Analyze channel power variations",
                "Generate network health report",
                "Identify performance trends and alarms"
            ]
        }
        
        return scenarios
    
    def get_expected_analysis_results(self, workflow_type: str) -> Dict[str, Any]:
        """Get expected analysis results for each workflow"""
        
        expected_results = {
            'spectrum_analyzer': {
                'domain': 'spectrum_analyzer',
                'expected_columns': ['frequency_hz', 'frequency_ghz', 'power_dbm'],
                'expected_visualizations': ['line_plot', 'scatter_plot'],
                'key_metrics': ['peak_power', 'noise_floor', 'snr'],
                'quality_indicators': ['frequency_resolution', 'dynamic_range']
            },
            'oscilloscope': {
                'domain': 'oscilloscope',
                'expected_columns': ['time_s', 'time_ns', 'voltage_v'],
                'expected_visualizations': ['line_plot', 'histogram'],
                'key_metrics': ['rise_time', 'fall_time', 'pulse_width'],
                'quality_indicators': ['signal_stability', 'noise_level']
            },
            'optical_measurements': {
                'domain': 'optical_measurements',
                'expected_columns': ['wavelength_nm', 'insertion_loss_db'],
                'expected_visualizations': ['line_plot', 'scatter_plot'],
                'key_metrics': ['insertion_loss', 'return_loss', 'pdl'],
                'quality_indicators': ['wavelength_accuracy', 'measurement_precision']
            },
            'laser_characterization': {
                'domain': 'laser_characterization',
                'expected_columns': ['current_ma', 'optical_power_mw'],
                'expected_visualizations': ['line_plot', 'scatter_plot'],
                'key_metrics': ['threshold_current', 'slope_efficiency', 'wavelength'],
                'quality_indicators': ['power_stability', 'spectral_quality']
            },
            'fiber_optic_test': {
                'domain': 'fiber_optic_test',
                'expected_columns': ['distance_km', 'total_loss_db'],
                'expected_visualizations': ['line_plot', 'scatter_plot'],
                'key_metrics': ['total_loss', 'connector_loss', 'splice_loss'],
                'quality_indicators': ['measurement_accuracy', 'event_detection']
            },
            'optical_network': {
                'domain': 'optical_network',
                'expected_columns': ['timestamp', 'average_channel_power_dbm'],
                'expected_visualizations': ['line_plot', 'heatmap'],
                'key_metrics': ['channel_power', 'osnr', 'ber'],
                'quality_indicators': ['network_stability', 'performance_consistency']
            }
        }
        
        return expected_results.get(workflow_type, {})
