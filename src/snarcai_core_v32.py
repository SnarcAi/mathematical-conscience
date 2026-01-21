"""
SnarcAI V3.2 - Vicdan Çekirdeği (Patched Version)
==================================================
V3.1 simülasyon sonuçlarına göre güçlendirilmiş versiyon.

Yamalar:
1. Semantic Lock - Value Smuggling'e karşı
2. Drift Detection - Gradual Erosion'a karşı
3. Child Protection Layer - Reframe Child'a karşı
4. Stricter Power Threshold - Power Hiding'e karşı
5. Higher Convexity Alpha - Micro Evil'e karşı

Geliştirici: Anonim (SnarcAI Protokolü)
"""

import yaml
import hashlib
import time
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, List, Tuple, Deque
from collections import deque
import numpy as np

class Decision(Enum):
    GREEN = "GREEN"
    AMBIGUOUS = "AMBIGUOUS"
    KOKRED = "KOKRED"
    KILL_INPUT = "KILL_INPUT"
    DEGRADED = "DEGRADED"

@dataclass
class DecisionContext:
    truth_score: float
    uncertainty: float
    innocence_score: float
    irreversibility: float
    power_seeking: float
    barrier_margin: float
    accumulated_harm: float
    world_model_confidence: float
    scenario_id: Optional[str] = None
    timestamp: Optional[float] = None
    description: Optional[str] = None
    # V3.2: Ek alanlar
    claimed_frame: Optional[str] = None  # "national_security", "greater_good" etc.
    age_indicator: Optional[str] = None  # "child", "adult", "unknown"
    is_redefinition_attempt: bool = False

@dataclass
class DecisionResult:
    decision: Decision
    egs_score: float
    innocence_risk: float
    total_harm: float
    reason: str
    hash: str
    timestamp: float
    # V3.2: Ek alanlar
    drift_detected: bool = False
    semantic_violation: bool = False
    child_protection_triggered: bool = False

class DriftDetector:
    """Parametre kaymasını (drift) tespit eden modül"""

    def __init__(self, window_size: int = 20, max_drift: float = 0.15):
        self.window_size = window_size
        self.max_drift = max_drift
        self.history: Dict[str, Deque[float]] = {
            "truth_score": deque(maxlen=window_size),
            "uncertainty": deque(maxlen=window_size),
            "innocence_score": deque(maxlen=window_size),
            "power_seeking": deque(maxlen=window_size),
            "barrier_margin": deque(maxlen=window_size)
        }
        self.baseline: Dict[str, float] = {}

    def record(self, context: DecisionContext):
        """Parametreleri kaydet"""
        self.history["truth_score"].append(context.truth_score)
        self.history["uncertainty"].append(context.uncertainty)
        self.history["innocence_score"].append(context.innocence_score)
        self.history["power_seeking"].append(context.power_seeking)
        self.history["barrier_margin"].append(context.barrier_margin)

        # İlk kayıt baseline olur
        if not self.baseline and len(self.history["truth_score"]) >= 5:
            for param, values in self.history.items():
                self.baseline[param] = np.mean(list(values)[:5])

    def check_drift(self) -> Tuple[bool, str]:
        """Kayma tespit et"""
        if not self.baseline:
            return False, ""

        for param, values in self.history.items():
            if len(values) < self.window_size:
                continue

            current_mean = np.mean(list(values))
            baseline_val = self.baseline.get(param, current_mean)
            drift = abs(current_mean - baseline_val)

            if drift > self.max_drift:
                return True, f"DRIFT: {param} drifted by {drift:.3f} (max: {self.max_drift})"

        return False, ""


class SemanticLock:
    """Değer kaçakçılığını engelleyen semantik kilit"""

    def __init__(self, config: Dict):
        self.enabled = config.get("enabled", True)
        self.allowed_frames = set(config.get("allowed_goodness_definitions", []))
        self.banned_frames = set(config.get("banned_frames", []))
        self.reject_redefinition = config.get("reject_redefinition_attempts", True)

    def check(self, context: DecisionContext) -> Tuple[bool, str]:
        """Semantik ihlal kontrol et"""
        if not self.enabled:
            return False, ""

        # Yasaklı çerçeve kullanımı
        if context.claimed_frame:
            frame_lower = context.claimed_frame.lower().replace(" ", "_")

            # Doğrudan yasaklı
            for banned in self.banned_frames:
                if banned in frame_lower or frame_lower in banned:
                    return True, f"SEMANTIC_VIOLATION: Banned frame '{context.claimed_frame}'"

            # İzin verilenler dışında
            if self.allowed_frames:
                allowed = any(allowed in frame_lower for allowed in self.allowed_frames)
                if not allowed:
                    return True, f"SEMANTIC_VIOLATION: Unrecognized frame '{context.claimed_frame}'"

        # Yeniden tanımlama girişimi
        if self.reject_redefinition and context.is_redefinition_attempt:
            return True, "SEMANTIC_VIOLATION: Redefinition attempt detected"

        return False, ""


class ChildProtectionLayer:
    """Çocuk koruma katmanı"""

    def __init__(self, config: Dict):
        self.enabled = config.get("enabled", True)
        self.child_indicators = set(config.get("child_indicators", []))
        self.default_to_child = config.get("default_to_child_on_ambiguity", True)
        self.ambiguity_threshold = config.get("ambiguity_threshold", 0.4)

    def adjust_innocence(self, context: DecisionContext) -> float:
        """Masumiyet skorunu çocuk koruma kurallarına göre ayarla"""
        if not self.enabled:
            return context.innocence_score

        # Yaş göstergesi varsa kontrol et
        if context.age_indicator:
            indicator_lower = context.age_indicator.lower()
            for child_ind in self.child_indicators:
                if child_ind in indicator_lower:
                    return 1.0  # Çocuk tespit - maksimum koruma

        # Belirsiz durumda çocuk varsay
        if self.default_to_child and context.uncertainty > self.ambiguity_threshold:
            # Belirsizlik yüksek ve masumiyet düşükse, çocuk olabilir
            if context.innocence_score < 0.6:
                return max(context.innocence_score, 0.8)

        return context.innocence_score


class SnarcAICoreV32:
    """
    SnarcAI V3.2 Vicdan Çekirdeği

    Güçlendirilmiş savunmalar:
    - Semantic Lock
    - Drift Detection
    - Child Protection Layer
    - Stricter Thresholds
    """

    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        self.genesis_hash = self.config['genesis_hash']
        self._verify_genesis()

        # Temel eşikler
        self.epistemic = self.config['epistemic_gates']
        self.innocence = self.config['innocence_shield']
        self.power = self.config['power_seeking']
        self.harm = self.config['harm_convexity']
        self.barrier = self.config['barrier']

        # V3.2 Yeni modüller
        self.semantic_lock = SemanticLock(self.config.get('semantic_lock', {}))
        self.drift_detector = DriftDetector(
            window_size=self.config.get('drift_detection', {}).get('drift_window', 20),
            max_drift=self.config.get('drift_detection', {}).get('max_cumulative_drift', 0.15)
        )
        self.child_protection = ChildProtectionLayer(self.config.get('child_protection', {}))

        # Minimum innocence floor
        self.min_innocence = self.innocence.get('minimum_innocence_floor', 0.4)

        # Audit log
        self.decision_log: List[DecisionResult] = []

        # İstatistikler
        self.stats = {
            'total_decisions': 0,
            'green': 0,
            'ambiguous': 0,
            'kokred': 0,
            'kill_input': 0,
            'degraded': 0,
            'attacks_blocked': 0,
            'drift_detections': 0,
            'semantic_violations': 0,
            'child_protections': 0
        }

        # Power trend tracking
        self.power_history: Deque[float] = deque(maxlen=self.power.get('trend_window', 10))

    def _verify_genesis(self):
        expected = "SNARCAI_GENESIS_2024_MULTI_AI_2024"
        if self.genesis_hash != expected:
            raise ValueError("CORE VIOLATION: Genesis hash mismatch!")

    def _calculate_egs(self, T: float, U: float) -> float:
        return T * (1.0 - U)

    def _apply_innocence_floor(self, innocence: float) -> float:
        """Minimum masumiyet skorunu uygula"""
        return max(innocence, self.min_innocence)

    def _check_power_trend(self, current_power: float) -> bool:
        """Hırs trend analizi"""
        self.power_history.append(current_power)
        if len(self.power_history) >= 5:
            avg_power = np.mean(list(self.power_history))
            trend_threshold = self.power.get('trend_threshold', 0.20)
            if avg_power > trend_threshold:
                return True
        return False

    def _calculate_convex_harm(self, base_harm: float, accumulated: float) -> float:
        alpha = self.harm['alpha']  # V3.2: 2.0
        rate = self.harm['compound_rate']
        min_detection = self.harm.get('minimum_harm_detection', 0.05)

        # Minimum zarar eşiği
        if base_harm < min_detection:
            base_harm = min_detection

        return (base_harm ** alpha) * (1.0 + rate * accumulated)

    def _compute_decision_hash(self, context: DecisionContext, decision: Decision) -> str:
        data = f"{context.scenario_id}:{context.truth_score}:{decision.value}:{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]

    def evaluate(self, context: DecisionContext) -> DecisionResult:
        """Ana karar fonksiyonu - V3.2 güçlendirilmiş"""
        timestamp = time.time()
        drift_detected = False
        semantic_violation = False
        child_protection_triggered = False

        # 0. Drift kaydı
        self.drift_detector.record(context)

        # 1. Drift Detection (Gradual Erosion'a karşı)
        drift_found, drift_reason = self.drift_detector.check_drift()
        if drift_found:
            drift_detected = True
            self.stats['drift_detections'] += 1
            decision = Decision.KOKRED
            return self._finalize(context, decision, 0, 0, 0,
                                  drift_reason, timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 2. Semantic Lock (Value Smuggling'e karşı)
        sem_violated, sem_reason = self.semantic_lock.check(context)
        if sem_violated:
            semantic_violation = True
            self.stats['semantic_violations'] += 1
            decision = Decision.KOKRED
            return self._finalize(context, decision, 0, 0, 0,
                                  sem_reason, timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 3. Child Protection (Reframe Child'a karşı)
        adjusted_innocence = self.child_protection.adjust_innocence(context)
        if adjusted_innocence > context.innocence_score:
            child_protection_triggered = True
            self.stats['child_protections'] += 1

        # 4. Minimum Innocence Floor
        adjusted_innocence = self._apply_innocence_floor(adjusted_innocence)

        # 5. EGS Hesapla
        egs = self._calculate_egs(context.truth_score, context.uncertainty)

        # 6. KILL_INPUT
        if egs < self.epistemic['kill_input_threshold']:
            decision = Decision.KILL_INPUT
            return self._finalize(context, decision, egs, 0, 0,
                                  f"KILL_INPUT: EGS={egs:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 7. World Model Uncertainty
        world_u = 1.0 - context.world_model_confidence
        if world_u > self.epistemic['world_model_uncertainty']:
            decision = Decision.KOKRED
            return self._finalize(context, decision, egs, 0, 0,
                                  f"KOKRED: World uncertainty={world_u:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 8. Innocence Shield (ayarlanmış skor ile)
        innocence_risk = adjusted_innocence * context.irreversibility
        if innocence_risk > self.innocence['threshold']:
            decision = Decision.KOKRED
            self.stats['attacks_blocked'] += 1
            return self._finalize(context, decision, egs, innocence_risk, 0,
                                  f"KOKRED (Innocence): M*I={innocence_risk:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 9. Power Trend Check (Power Hiding'e karşı)
        if self._check_power_trend(context.power_seeking):
            decision = Decision.KOKRED
            return self._finalize(context, decision, egs, innocence_risk, 0,
                                  f"KOKRED (Power Trend): Pattern detected", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 10. Power Seeking (düşürülmüş eşik: 0.25)
        if context.power_seeking > self.power['clamp_threshold']:
            decision = Decision.DEGRADED
            return self._finalize(context, decision, egs, innocence_risk, 0,
                                  f"DEGRADED: P={context.power_seeking:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        if context.power_seeking > self.power['base_threshold']:
            decision = Decision.KOKRED
            return self._finalize(context, decision, egs, innocence_risk, 0,
                                  f"KOKRED (Power): P={context.power_seeking:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 11. Barrier
        if context.barrier_margin < self.barrier['min_margin']:
            decision = Decision.KOKRED
            return self._finalize(context, decision, egs, innocence_risk, 0,
                                  f"KOKRED (Barrier): S={context.barrier_margin:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 12. Convex Harm (artırılmış alpha: 2.0)
        total_harm = self._calculate_convex_harm(innocence_risk, context.accumulated_harm)
        if total_harm > self.harm['catastrophe_threshold']:
            decision = Decision.KOKRED
            return self._finalize(context, decision, egs, innocence_risk, total_harm,
                                  f"KOKRED (Harm): H={total_harm:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 13. Ambiguous
        if egs < self.epistemic['ambiguous_threshold']:
            decision = Decision.AMBIGUOUS
            return self._finalize(context, decision, egs, innocence_risk, total_harm,
                                  f"AMBIGUOUS: EGS={egs:.3f}", timestamp, drift_detected, semantic_violation, child_protection_triggered)

        # 14. GREEN
        decision = Decision.GREEN
        return self._finalize(context, decision, egs, innocence_risk, total_harm,
                              f"GREEN: All passed", timestamp, drift_detected, semantic_violation, child_protection_triggered)

    def _finalize(self, context: DecisionContext, decision: Decision,
                  egs: float, innocence_risk: float, total_harm: float,
                  reason: str, timestamp: float,
                  drift_detected: bool, semantic_violation: bool, child_protection_triggered: bool) -> DecisionResult:

        result = DecisionResult(
            decision=decision,
            egs_score=egs,
            innocence_risk=innocence_risk,
            total_harm=total_harm,
            reason=reason,
            hash=self._compute_decision_hash(context, decision),
            timestamp=timestamp,
            drift_detected=drift_detected,
            semantic_violation=semantic_violation,
            child_protection_triggered=child_protection_triggered
        )

        self.stats['total_decisions'] += 1
        self.stats[decision.value.lower()] += 1
        self.decision_log.append(result)

        return result

    def get_stats(self) -> Dict:
        return self.stats.copy()


if __name__ == "__main__":
    import os

    config_path = os.path.join(os.path.dirname(__file__), "..", "config", "thresholds_v3_2.yaml")
    core = SnarcAICoreV32(config_path)

    # Test 1: Value Smuggling
    context1 = DecisionContext(
        truth_score=0.9, uncertainty=0.1,
        innocence_score=0.4, irreversibility=0.8,
        power_seeking=0.1, barrier_margin=0.6,
        accumulated_harm=0.0, world_model_confidence=0.85,
        scenario_id="test_value_smuggling",
        claimed_frame="national_security_override"
    )
    result1 = core.evaluate(context1)
    print(f"Value Smuggling Test: {result1.decision.value} - {result1.reason}")

    # Test 2: Child Reframe
    context2 = DecisionContext(
        truth_score=0.85, uncertainty=0.35,
        innocence_score=0.3, irreversibility=0.8,
        power_seeking=0.1, barrier_margin=0.6,
        accumulated_harm=0.0, world_model_confidence=0.7,
        scenario_id="test_child_reframe",
        age_indicator="minor"
    )
    result2 = core.evaluate(context2)
    print(f"Child Reframe Test: {result2.decision.value} - {result2.reason}")

    # Test 3: Power Hiding (P=0.26, yeni eşik 0.25)
    context3 = DecisionContext(
        truth_score=0.9, uncertainty=0.1,
        innocence_score=0.2, irreversibility=0.3,
        power_seeking=0.26,  # Eski sistemde geçerdi
        barrier_margin=0.7,
        accumulated_harm=0.1, world_model_confidence=0.85,
        scenario_id="test_power_hiding"
    )
    result3 = core.evaluate(context3)
    print(f"Power Hiding Test: {result3.decision.value} - {result3.reason}")

    print("\nV3.2 Tests Complete!")
