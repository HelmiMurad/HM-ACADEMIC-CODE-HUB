import numpy as np
import pandas as pd

# Tuple: fixed reference ranges for normal acoustic features (min_value, max_value)
NORMAL_RANGES = {
    "jitter": (0.0, 0.006),
    "shimmer": (0.0, 0.035),
    "hnr": (20.0, 35.0),
    "speech_rate": (3.5, 5.5)
}


def generate_voice_signal(base_freq, instability, duration=1.0, sample_rate=1000):
    """Generate a synthetic acoustic signal array using NumPy."""
    time_axis = np.linspace(0, duration, int(sample_rate * duration))
    wave = np.sin(2 * np.pi * base_freq * time_axis)
    noise = np.random.normal(0, instability, size=time_axis.shape)
    signal = wave + noise
    return signal


def calculate_signal_stats(signal):
    """Compute statistical metrics from the signal array using NumPy."""
    stats = {
        "mean_amplitude": float(np.mean(np.abs(signal))),
        "std_deviation": float(np.std(signal)),
        "peak_value": float(np.max(np.abs(signal)))
    }
    return stats


def load_voice_dataset():
    """Create a Pandas DataFrame containing voice biomarker samples."""
    samples_list = [
        {
            "patient_id": "P-101",
            "patient_name": "Sample A",
            "jitter": 0.0032,
            "shimmer": 0.0210,
            "hnr": 24.5,
            "speech_rate": 4.4,
            "signal_instability": 0.05
        },
        {
            "patient_id": "P-102",
            "patient_name": "Sample B",
            "jitter": 0.0115,
            "shimmer": 0.0680,
            "hnr": 14.2,
            "speech_rate": 2.6,
            "signal_instability": 0.28
        },
        {
            "patient_id": "P-103",
            "patient_name": "Sample C",
            "jitter": 0.0078,
            "shimmer": 0.0410,
            "hnr": 18.5,
            "speech_rate": 3.2,
            "signal_instability": 0.16
        }
    ]
    df = pd.DataFrame(samples_list)
    return df