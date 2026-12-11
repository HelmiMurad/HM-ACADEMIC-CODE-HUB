from data_handler import NORMAL_RANGES


class BaseVoiceSystem:
    """Base class for voice analysis systems."""

    def __init__(self, patient_id, patient_name):
        self.patient_id = patient_id
        self.patient_name = patient_name

    def analyze(self):
        return "General voice check initialized."


class AcousticAnalyzer(BaseVoiceSystem):
    """Single inheritance from BaseVoiceSystem: detects abnormal voice indicators."""

    def __init__(self, patient_id, patient_name, jitter, shimmer, hnr, speech_rate):
        super().__init__(patient_id, patient_name)
        self.jitter = jitter
        self.shimmer = shimmer
        self.hnr = hnr
        self.speech_rate = speech_rate

    def analyze(self):
        detected_indicators = set()

        if self.jitter > NORMAL_RANGES["jitter"][1]:
            detected_indicators.add("High_Jitter")

        if self.shimmer > NORMAL_RANGES["shimmer"][1]:
            detected_indicators.add("High_Shimmer")

        if self.hnr < NORMAL_RANGES["hnr"][0]:
            detected_indicators.add("Low_HNR")

        if self.speech_rate < NORMAL_RANGES["speech_rate"][0]:
            detected_indicators.add("Slow_Speech")

        return detected_indicators


class RiskScoringMixin:
    """Mixin class for risk scoring - supports multiple inheritance."""

    def evaluate_risk(self, indicator_count, signal_std=0.0, age_factor=1.0):
        base_score = indicator_count * 20
        signal_penalty = signal_std * 50
        total_score = (base_score + signal_penalty) * age_factor
        return round(total_score, 2)


class NeuroDiagnosticSystem(AcousticAnalyzer, RiskScoringMixin):
    """Multilevel and multiple inheritance combining acoustic analysis and risk scoring."""

    def __init__(self, patient_id, patient_name, jitter, shimmer, hnr, speech_rate, signal_std):
        super().__init__(patient_id, patient_name, jitter, shimmer, hnr, speech_rate)
        self.signal_std = signal_std

    def analyze(self, age_factor=1.0):
        indicators = super().analyze()
        risk_score = self.evaluate_risk(len(indicators), self.signal_std, age_factor)

        if risk_score >= 60:
            status = "High Neurological Risk (Requires Specialist)"
        elif risk_score >= 25:
            status = "Moderate Indicators (Follow-up Recommended)"
        else:
            status = "Normal Voice Profile"

        return {
            "patient_id": self.patient_id,
            "indicators": indicators,
            "risk_score": risk_score,
            "status": status,
        }