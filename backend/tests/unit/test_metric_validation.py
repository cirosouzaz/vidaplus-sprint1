"""
Testes unitários — validações de métricas de saúde.
Execute com: pytest tests/unit/test_metric_validation.py -v
"""

import pytest


# ──────────────────────────────────────────────
# Funções de validação (extraídas do service)
# ──────────────────────────────────────────────

def classify_blood_pressure(systolic: float, diastolic: float) -> str:
    """Classifica a pressão arterial conforme diretrizes da SBC."""
    if systolic < 90 or diastolic < 60:
        return "hipotensao"
    if systolic < 120 and diastolic < 80:
        return "normal"
    if systolic < 130 and diastolic < 80:
        return "elevada"
    if systolic < 140 or diastolic < 90:
        return "hipertensao_estagio1"
    return "hipertensao_estagio2"


def is_value_in_range(metric_type: str, value: float, value2: float | None = None) -> bool:
    """Verifica se um valor está dentro da faixa biologicamente aceitável."""
    ranges = {
        "peso":           (2, 650),
        "glicemia":       (20, 600),
        "frequencia_cardiaca": (20, 300),
        "saturacao_o2":   (50, 100),
        "temperatura":    (30.0, 45.0),
    }
    if metric_type == "pressao_arterial":
        if value2 is None:
            return False
        return 50 <= value <= 300 and 30 <= value2 <= 200

    lo, hi = ranges.get(metric_type, (0, 99999))
    return lo <= value <= hi


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    if height_cm <= 0:
        raise ValueError("Altura deve ser maior que zero.")
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def classify_bmi(bmi: float) -> str:
    if bmi < 18.5:
        return "abaixo_do_peso"
    if bmi < 25.0:
        return "peso_normal"
    if bmi < 30.0:
        return "sobrepeso"
    return "obesidade"


# ──────────────────────────────────────────────
# TESTES — Pressão Arterial
# ──────────────────────────────────────────────

class TestBloodPressureClassification:
    def test_normal(self):
        assert classify_blood_pressure(115, 75) == "normal"

    def test_elevated(self):
        assert classify_blood_pressure(125, 79) == "elevada"

    def test_stage1_hypertension(self):
        assert classify_blood_pressure(135, 85) == "hipertensao_estagio1"

    def test_stage2_hypertension(self):
        assert classify_blood_pressure(160, 100) == "hipertensao_estagio2"

    def test_hypotension(self):
        assert classify_blood_pressure(85, 55) == "hipotensao"

    @pytest.mark.parametrize("sys,dia,expected", [
        (118, 78, "normal"),
        (128, 78, "elevada"),
        (138, 88, "hipertensao_estagio1"),
        (145, 95, "hipertensao_estagio2"),
    ])
    def test_parametrized_cases(self, sys, dia, expected):
        assert classify_blood_pressure(sys, dia) == expected


# ──────────────────────────────────────────────
# TESTES — Validação de Intervalo
# ──────────────────────────────────────────────

class TestValueRangeValidation:
    def test_normal_weight(self):
        assert is_value_in_range("peso", 70.0) is True

    def test_impossibly_high_weight(self):
        assert is_value_in_range("peso", 700.0) is False

    def test_zero_weight(self):
        assert is_value_in_range("peso", 0.0) is False

    def test_normal_blood_pressure(self):
        assert is_value_in_range("pressao_arterial", 120.0, 80.0) is True

    def test_blood_pressure_missing_diastolic(self):
        assert is_value_in_range("pressao_arterial", 120.0, None) is False

    def test_impossible_systolic(self):
        assert is_value_in_range("pressao_arterial", 500.0, 80.0) is False

    def test_normal_glucose(self):
        assert is_value_in_range("glicemia", 100.0) is True

    def test_dangerously_low_oxygen(self):
        # 45% spo2 é biologicamente impossível como leitura real
        assert is_value_in_range("saturacao_o2", 45.0) is False

    def test_normal_temperature(self):
        assert is_value_in_range("temperatura", 36.5) is True

    def test_impossible_temperature(self):
        assert is_value_in_range("temperatura", 50.0) is False


# ──────────────────────────────────────────────
# TESTES — IMC
# ──────────────────────────────────────────────

class TestBMICalculation:
    def test_normal_bmi(self):
        bmi = calculate_bmi(70, 175)
        assert bmi == 22.9

    def test_overweight(self):
        bmi = calculate_bmi(90, 175)
        assert classify_bmi(bmi) == "sobrepeso"

    def test_obesity(self):
        bmi = calculate_bmi(120, 175)
        assert classify_bmi(bmi) == "obesidade"

    def test_underweight(self):
        bmi = calculate_bmi(50, 175)
        assert classify_bmi(bmi) == "abaixo_do_peso"

    def test_zero_height_raises(self):
        with pytest.raises(ValueError, match="Altura deve ser maior que zero"):
            calculate_bmi(70, 0)

    def test_bmi_rounding(self):
        bmi = calculate_bmi(68.3, 172.5)
        assert isinstance(bmi, float)
        assert len(str(bmi).split(".")[-1]) <= 1
