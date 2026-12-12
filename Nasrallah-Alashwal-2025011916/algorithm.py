from collections import deque


class ResourceAnalyzer:
    """
    خوارزمية المتوسط المتحرك بالنافذة المنزلقة (Sliding Window Moving Average)
    لحساب متوسط استهلاك الموارد، ومؤشر الضغط العام، وتصنيف حالة النظام.
    """

    def __init__(self, window_size: int = 5, warning_limit: float = 70.0, critical_limit: float = 85.0):
        self.window_size = window_size
        self.warning_limit = warning_limit
        self.critical_limit = critical_limit
        self.cpu_history = deque(maxlen=window_size)
        self.ram_history = deque(maxlen=window_size)

    def reset(self):
        """إعادة تفريغ سجل النافذة المنزلقة."""
        self.cpu_history.clear()
        self.ram_history.clear()

    def analyze(self, cpu: float, ram: float, disk: float) -> dict:
        """
        تحليل قراءة واحدة وإرجاع المتوسطات، مؤشر الضغط، الحالة، والتوصية.
        """
        # 1. إضافة القراءات الجديدة إلى النافذة المنزلقة
        self.cpu_history.append(cpu)
        self.ram_history.append(ram)

        # 2. حساب المتوسط المتحرك للمعالج والذاكرة
        cpu_avg = sum(self.cpu_history) / len(self.cpu_history)
        ram_avg = sum(self.ram_history) / len(self.ram_history)

        # 3. حساب مؤشر الضغط المركب بأوزان محددة (CPU 50%, RAM 35%, Disk 15%)
        pressure_index = (cpu_avg * 0.50) + (ram_avg * 0.35) + (disk * 0.15)

        # 4. تصنيف حالة النظام بناءً على أعلى متوسط أو مؤشر الضغط
        peak_load = max(cpu_avg, ram_avg)
        if peak_load >= self.critical_limit or pressure_index >= 85.0:
            state = "حرج"
            advice = "الضغط مرتفع جداً؛ أغلق البرامج غير الضرورية أو افحص العمليات الثقيلة."
        elif peak_load >= self.warning_limit or pressure_index >= 70.0:
            state = "تحذير"
            advice = "الاستهلاك مرتفع نسبياً؛ راقب القراءات القادمة للتأكد من استقراره."
        else:
            state = "طبيعي"
            advice = "النظام يعمل بكفاءة واستقرار ضمن الحدود الآمنة."

        # 5. رصد القفزة المفاجئة في المعالج مقارنة بمتوسط القراءات السابقة
        sudden_spike = False
        if len(self.cpu_history) > 1:
            previous_list = list(self.cpu_history)[:-1]
            prev_cpu_avg = sum(previous_list) / len(previous_list)
            if (cpu - prev_cpu_avg) >= 25.0:
                sudden_spike = True

        return {
            "cpu": round(cpu, 2),
            "ram": round(ram, 2),
            "disk": round(disk, 2),
            "cpu_avg": round(cpu_avg, 2),
            "ram_avg": round(ram_avg, 2),
            "pressure_index": round(pressure_index, 2),
            "state": state,
            "sudden_spike": sudden_spike,
            "advice": advice,
            "samples_count": len(self.cpu_history),
        }