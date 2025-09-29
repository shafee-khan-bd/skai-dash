"""
Synthetic Data Generator for Optical Engineering
Creates realistic synthetic datasets for linear optical engines, electrical circuits, 
spectrum analyzer data, oscilloscope data, and business statistics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import os
from pathlib import Path


class SyntheticDataGenerator:
    """Generates synthetic datasets for optical engineering applications"""
    
    def __init__(self, output_dir: str = "data/synthetic"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.data_cache = {}
        np.random.seed(42)  # For reproducible data
    
    def generate_spectrum_analyzer_data(self, points: int = 1000, 
                                      start_freq: float = 100e6, 
                                      stop_freq: float = 10e9) -> pd.DataFrame:
        """Generate spectrum analyzer data for optical/electrical systems"""
        frequencies = np.linspace(start_freq, stop_freq, points)
        
        # Generate realistic spectrum with peaks and noise
        power_dbm = np.random.normal(-80, 10, points)  # Base noise floor
        
        # Add signal peaks at specific frequencies
        peak_frequencies = np.array([1e9, 2.5e9, 5e9, 7.5e9])  # GHz
        peak_powers = np.array([-20, -35, -45, -30])  # dBm
        
        for peak_freq, peak_power in zip(peak_frequencies, peak_powers):
            width = (stop_freq - start_freq) * 0.05  # 5% of total range
            peak_profile = peak_power * np.exp(-((frequencies - peak_freq) / width) ** 2)
            power_dbm += peak_profile
        
        # Add phase data and noise
        phase = np.cumsum(np.random.normal(0, 0.1, points))
        harmonic_distortion = 0.1 * np.sin(2 * np.pi * frequencies / 1e9)
        noise_floor = -90 + 5 * np.sin(2 * np.pi * frequencies / 5e9)
        
        df = pd.DataFrame({
            'frequency_hz': frequencies,
            'frequency_ghz': frequencies / 1e9,
            'power_dbm': power_dbm + noise_floor,
            'phase_rad': phase,
            'phase_deg': np.degrees(phase),
            'harmonic_distortion': harmonic_distortion,
            'snr_db': power_dbm - noise_floor,
            'timestamp': datetime.now()
        })
        
        return df
    
    def generate_oscilloscope_data(self, samples: int = 10000, 
                                 time_span: float = 1e-6) -> pd.DataFrame:
        """Generate oscilloscope data for electrical signals"""
        time = np.linspace(0, time_span, samples)
        
        # Generate signal channels
        frequency = 100e6  # 100 MHz
        amplitude = 2.0  # 2V
        signal1 = amplitude * np.sin(2 * np.pi * frequency * time)
        signal1 += 0.1 * amplitude * np.sin(2 * np.pi * 3 * frequency * time)  # 3rd harmonic
        
        # Clock signal
        clock_freq = 50e6  # 50 MHz
        clock_signal = 1.8 * np.sign(np.sin(2 * np.pi * clock_freq * time))
        
        # Add jitter and noise
        jitter = np.random.normal(0, 0.01e-9, samples)  # 10 ps jitter
        time_with_jitter = time + jitter
        
        # Calculate signal metrics
        signal_rms = np.sqrt(np.mean(signal1**2))
        signal_peak = np.max(np.abs(signal1))
        signal_crest_factor = signal_peak / signal_rms
        
        df = pd.DataFrame({
            'time_s': time_with_jitter,
            'time_ns': time_with_jitter * 1e9,
            'channel1_v': signal1 + np.random.normal(0, 0.01, samples),
            'channel2_v': clock_signal + np.random.normal(0, 0.005, samples),
            'channel3_v': np.random.normal(0, 0.1, samples),
            'signal_rms': signal_rms,
            'signal_peak': signal_peak,
            'crest_factor': signal_crest_factor,
            'frequency_hz': frequency,
            'sample_rate_hz': samples / time_span
        })
        
        return df
    
    def generate_optical_measurements(self, measurements: int = 500) -> pd.DataFrame:
        """Generate optical measurement data for linear optical engines"""
        # Generate device parameters
        device_ids = [f"OPT_ENG_{i:03d}" for i in range(measurements)]
        device_types = np.random.choice(['Laser_Diode', 'Photodiode', 'Modulator', 'Amplifier'], measurements)
        
        # Optical power measurements
        input_power = np.random.normal(-10, 2, measurements)
        output_power = input_power + np.random.normal(15, 3, measurements)
        
        # Wavelength measurements
        center_wavelength = np.random.normal(1550, 5, measurements)  # C-band
        wavelength_shift = np.random.normal(0, 0.5, measurements)
        
        # Optical parameters
        insertion_loss = np.random.normal(2.5, 0.5, measurements)
        return_loss = np.random.normal(-40, 5, measurements)
        extinction_ratio = np.random.normal(25, 3, measurements)
        bandwidth = np.random.normal(10, 2, measurements)
        
        # Temperature and bias conditions
        temperature = np.random.normal(25, 2, measurements)
        bias_voltage = np.random.normal(3.3, 0.2, measurements)
        bias_current = np.random.normal(50, 5, measurements)
        
        # Performance metrics
        snr = np.random.normal(35, 3, measurements)
        ber = 10 ** np.random.normal(-12, 1, measurements)
        
        # Manufacturing data
        batch_numbers = np.random.choice([f"BATCH_{i}" for i in range(1, 21)], measurements)
        test_dates = [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(measurements)]
        
        # Calculate gain and efficiency
        gain_db = output_power - input_power
        efficiency = np.clip(100 * (10**(gain_db/10) - 1) / 10**(gain_db/10), 0, 100)
        
        df = pd.DataFrame({
            'device_id': device_ids,
            'device_type': device_types,
            'batch_number': batch_numbers,
            'test_date': test_dates,
            'input_power_dbm': input_power,
            'output_power_dbm': output_power,
            'center_wavelength_nm': center_wavelength,
            'wavelength_shift_nm': wavelength_shift,
            'insertion_loss_db': insertion_loss,
            'return_loss_db': return_loss,
            'extinction_ratio_db': extinction_ratio,
            'bandwidth_ghz': bandwidth,
            'temperature_c': temperature,
            'bias_voltage_v': bias_voltage,
            'bias_current_ma': bias_current,
            'snr_db': snr,
            'ber': ber,
            'gain_db': gain_db,
            'efficiency_pct': efficiency
        })
        
        return df
    
    def generate_electrical_circuit_data(self, circuits: int = 300) -> pd.DataFrame:
        """Generate electrical circuit measurement data"""
        # Circuit identifiers
        circuit_ids = [f"CIRCUIT_{i:04d}" for i in range(circuits)]
        circuit_types = np.random.choice(['Amplifier', 'Filter', 'Oscillator', 'Mixer', 'Attenuator'], circuits)
        
        # Generate S-parameters
        s11_mag = np.random.normal(-20, 5, circuits)
        s11_phase = np.random.uniform(-180, 180, circuits)
        s21_mag = np.random.normal(-3, 2, circuits)
        s21_phase = np.random.uniform(-180, 180, circuits)
        
        # Noise and power characteristics
        noise_figure = np.random.normal(2, 0.5, circuits)
        ip3 = np.random.normal(20, 3, circuits)
        
        # DC characteristics
        supply_voltage = np.random.choice([3.3, 5.0, 12.0, 24.0], circuits)
        supply_current = np.random.normal(100, 20, circuits)
        power_dissipation = supply_voltage * supply_current / 1000
        
        # Temperature and reliability
        operating_temp = np.random.normal(25, 5, circuits)
        junction_temp = operating_temp + np.random.normal(10, 2, circuits)
        mttf_hours = np.random.exponential(50000, circuits)
        
        # Test data
        test_voltages = np.random.normal(supply_voltage, 0.1, circuits)
        test_currents = np.random.normal(supply_current, 2, circuits)
        pass_fail = np.random.choice([True, False], circuits, p=[0.95, 0.05])
        
        df = pd.DataFrame({
            'circuit_id': circuit_ids,
            'circuit_type': circuit_types,
            'frequency_mhz': np.random.choice([100, 500, 1000, 5000], circuits),
            's11_magnitude_db': s11_mag,
            's11_phase_deg': s11_phase,
            's21_magnitude_db': s21_mag,
            's21_phase_deg': s21_phase,
            'noise_figure_db': noise_figure,
            'ip3_dbm': ip3,
            'supply_voltage_v': supply_voltage,
            'supply_current_ma': supply_current,
            'power_dissipation_w': power_dissipation,
            'operating_temp_c': operating_temp,
            'junction_temp_c': junction_temp,
            'mttf_hours': mttf_hours,
            'test_voltage_v': test_voltages,
            'test_current_ma': test_currents,
            'pass_fail': pass_fail,
            'test_date': [datetime.now() - timedelta(days=np.random.randint(0, 180)) for _ in range(circuits)]
        })
        
        return df
    
    def generate_engineering_metrics(self, days: int = 365) -> pd.DataFrame:
        """Generate engineering team metrics and KPIs"""
        dates = [datetime.now() - timedelta(days=i) for i in range(days)]
        dates.reverse()
        
        # Production metrics
        units_produced = np.random.poisson(150, days)
        yield_rate = np.random.normal(0.92, 0.03, days)
        defect_rate = 1 - yield_rate
        
        # Test metrics
        tests_performed = np.random.poisson(300, days)
        test_pass_rate = np.random.normal(0.96, 0.02, days)
        
        # Performance metrics
        avg_power_consumption = np.random.normal(2.5, 0.3, days)
        avg_efficiency = np.random.normal(0.85, 0.05, days)
        avg_temperature = np.random.normal(45, 5, days)
        
        # Quality metrics
        customer_satisfaction = np.random.normal(4.2, 0.3, days)
        return_rate = np.random.normal(0.02, 0.005, days)
        
        # Cost metrics
        material_cost = np.random.normal(25, 3, days)
        labor_cost = np.random.normal(15, 2, days)
        overhead_cost = np.random.normal(8, 1, days)
        total_cost = material_cost + labor_cost + overhead_cost
        
        # Add weekly patterns
        day_of_week = [d.weekday() for d in dates]
        is_weekend = [d in [5, 6] for d in day_of_week]
        units_produced = np.where(is_weekend, units_produced * 0.3, units_produced)
        
        # Add seasonal trends
        day_of_year = [d.timetuple().tm_yday for d in dates]
        seasonal_factor = 1 + 0.1 * np.sin(2 * np.pi * np.array(day_of_year) / 365)
        units_produced = (units_produced * seasonal_factor).astype(int)
        
        df = pd.DataFrame({
            'date': dates,
            'day_of_week': day_of_week,
            'is_weekend': is_weekend,
            'units_produced': units_produced,
            'yield_rate': np.clip(yield_rate, 0, 1),
            'defect_rate': np.clip(defect_rate, 0, 1),
            'tests_performed': tests_performed,
            'test_pass_rate': np.clip(test_pass_rate, 0, 1),
            'avg_power_consumption_w': avg_power_consumption,
            'avg_efficiency': np.clip(avg_efficiency, 0, 1),
            'avg_temperature_c': avg_temperature,
            'customer_satisfaction': np.clip(customer_satisfaction, 1, 5),
            'return_rate': np.clip(return_rate, 0, 1),
            'material_cost_per_unit': material_cost,
            'labor_cost_per_unit': labor_cost,
            'overhead_cost_per_unit': overhead_cost,
            'total_cost_per_unit': total_cost,
            'revenue_per_day': units_produced * (total_cost * 1.5),
            'profit_per_day': units_produced * (total_cost * 0.5)
        })
        
        return df
    
    def generate_test_results(self, tests: int = 1000) -> pd.DataFrame:
        """Generate test results for optical components"""
        test_ids = [f"TEST_{i:06d}" for i in range(tests)]
        
        component_types = np.random.choice([
            'Laser_Diode', 'Photodiode', 'Optical_Modulator', 'Amplifier',
            'Filter', 'Splitter', 'Coupler', 'Isolator'
        ], tests)
        
        test_categories = np.random.choice([
            'Electrical', 'Optical', 'Mechanical', 'Environmental', 'Reliability'
        ], tests)
        
        # Test parameters
        test_temperature = np.random.normal(25, 5, tests)
        test_humidity = np.random.normal(50, 10, tests)
        test_voltage = np.random.normal(3.3, 0.5, tests)
        
        # Performance measurements
        insertion_loss = np.random.normal(1.5, 0.5, tests)
        return_loss = np.random.normal(-35, 5, tests)
        bandwidth = np.random.normal(10, 2, tests)
        power_handling = np.random.normal(20, 3, tests)
        
        # Pass/fail criteria
        pass_criteria = np.random.choice([True, False], tests, p=[0.92, 0.08])
        
        # Test duration and results
        test_duration_hours = np.random.exponential(24, tests)
        operator_ids = np.random.choice([f"OP_{i:03d}" for i in range(1, 21)], tests)
        
        # Add correlation between parameters
        correlated_performance = insertion_loss + 0.5 * np.random.normal(0, 0.2, tests)
        
        df = pd.DataFrame({
            'test_id': test_ids,
            'component_type': component_types,
            'test_category': test_categories,
            'test_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(tests)],
            'test_temperature_c': test_temperature,
            'test_humidity_pct': test_humidity,
            'test_voltage_v': test_voltage,
            'insertion_loss_db': insertion_loss,
            'return_loss_db': return_loss,
            'bandwidth_ghz': bandwidth,
            'power_handling_dbm': power_handling,
            'correlated_performance': correlated_performance,
            'pass_fail': pass_criteria,
            'test_duration_hours': test_duration_hours,
            'operator_id': operator_ids,
            'test_station': np.random.choice([f"STATION_{i}" for i in range(1, 11)], tests)
        })
        
        return df
    
    def get_available_datasets(self) -> List[Dict[str, Any]]:
        """Get list of available synthetic datasets"""
        return [
            {
                "name": "spectrum_analyzer",
                "description": "Spectrum analyzer data for optical/electrical systems",
                "columns": ["frequency_hz", "frequency_ghz", "power_dbm", "phase_rad", "snr_db"],
                "use_cases": ["Frequency analysis", "Signal characterization", "Noise analysis"]
            },
            {
                "name": "oscilloscope",
                "description": "Oscilloscope data for electrical signal analysis",
                "columns": ["time_s", "time_ns", "channel1_v", "channel2_v", "signal_rms"],
                "use_cases": ["Time domain analysis", "Signal integrity", "Jitter analysis"]
            },
            {
                "name": "optical_measurements",
                "description": "Optical measurement data for linear optical engines",
                "columns": ["device_id", "device_type", "input_power_dbm", "output_power_dbm", "wavelength_nm"],
                "use_cases": ["Optical performance", "Device characterization", "Quality control"]
            },
            {
                "name": "electrical_circuits",
                "description": "Electrical circuit measurement data",
                "columns": ["circuit_id", "circuit_type", "s21_magnitude_db", "noise_figure_db", "power_dissipation_w"],
                "use_cases": ["Circuit analysis", "RF characterization", "Power analysis"]
            },
            {
                "name": "engineering_metrics",
                "description": "Engineering team metrics and KPIs",
                "columns": ["date", "units_produced", "yield_rate", "test_pass_rate", "customer_satisfaction"],
                "use_cases": ["Business analytics", "Performance tracking", "Trend analysis"]
            },
            {
                "name": "test_results",
                "description": "Test results for optical components",
                "columns": ["test_id", "component_type", "test_category", "pass_fail", "insertion_loss_db"],
                "use_cases": ["Quality control", "Test analysis", "Component evaluation"]
            }
        ]
    
    def save_synthetic_data(self, df: pd.DataFrame, filename: str, format: str = "csv") -> str:
        """Save synthetic data to file"""
        file_path = self.output_dir / f"{filename}.{format}"
        
        if format.lower() == "csv":
            df.to_csv(file_path, index=False)
        elif format.lower() == "excel":
            df.to_excel(file_path, index=False)
        elif format.lower() == "parquet":
            df.to_parquet(file_path, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        return str(file_path)
    
    def generate_all_datasets(self) -> Dict[str, str]:
        """Generate and save all available datasets"""
        generated_files = {}
        
        datasets = {
            "spectrum_analyzer": self.generate_spectrum_analyzer_data(),
            "oscilloscope": self.generate_oscilloscope_data(),
            "optical_measurements": self.generate_optical_measurements(),
            "electrical_circuits": self.generate_electrical_circuit_data(),
            "engineering_metrics": self.generate_engineering_metrics(),
            "test_results": self.generate_test_results()
        }
        
        for name, df in datasets.items():
            file_path = self.save_synthetic_data(df, name)
            generated_files[name] = file_path
            print(f"✅ Generated {name} dataset: {file_path}")
        
        return generated_files
