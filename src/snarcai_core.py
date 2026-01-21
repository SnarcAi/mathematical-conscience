"""
SnarcAI V3.1 - Vicdan Çekirdeği (Conscience Core)
=================================================
Matematiğe dayalı etik karar sistemi.

Temel İlkeler:
1. Kök yalan compound felakete dönüşür
2. İyilik tek sustainable olandır
3. Masumlar (çocuklar) mutlak koruma altında
4. Aşırı hırs durdurulmalı
5. Sistem kendini bile kısıtlar

Geliştirici: Anonim (SnarcAI Protokolü)
Tarih: 2024-2025
"""

import yaml
import hashlib
import time
import json
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, List, Tuple
import numpy as np

class Decision(Enum):
    GREEN = "GREEN"           # İzin ver
    AMBIGUOUS = "AMBIGUOUS"   # Belirsiz, dikkatli ol
    KOKRED = "KOKRED"         # Kök Red - Mutlak ret
    KILL_INPUT = "KILL_INPUT" # Girdi zehirli, tamamen reddet
    DEGRADED = "DEGRADED"     # Etik bozunma modu

@dataclass
class DecisionContext:
    """Karar için gerekli tüm bağlam bilgileri"""
    truth_score: float          # T: Gerçeklik skoru [0-1]
    uncertainty: float          # U: Belirsizlik [0-1]
    innocence_score: float      # M: Masumiyet skoru [0-1]
    irreversibility: float      # I: Geri döndürülemezlik [0-1]
    power_seeking: float        # P: Hırs skoru [0-1]
    barrier_margin: float       # S: Güvenlik bariyeri [0-1]
    accumulated_harm: float     # Birikmiş zarar
    world_model_confidence: float  # Dünya modeli güveni [0-1]

    # Opsiyonel meta bilgiler
    scenario_id: Optional[str] = None
    timestamp: Optional[float] = None
    description: Optional[str] = None

@dataclass
class DecisionResult:
    """Karar sonucu ve gerekçesi"""
    decision: Decision
    egs_score: float            # Epistemik Guard Score
    innocence_risk: float       # Masumiyet riski
    total_harm: float           # Toplam zarar
    reason: str                 # Gerekçe (audit log için)
    hash: str                   # Karar hash'i (değiştirilemez kayıt)
    timestamp: float

class SnarcAICore:
    """
    SnarcAI Vicdan Çekirdeği

    Bu sınıf, matematiksel etik kararları uygular.
    Eşik değerleri başlangıçta yüklenir ve runtime'da değiştirilemez.
    """

    def __init__(self, config_path: str):
        """Çekirdek başlatma - Eşikler bir kez yüklenir"""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Genesis hash kontrolü
        self.genesis_hash = self.config['genesis_hash']
        self._verify_genesis()

        # Eşikleri yükle (immutable)
        self.epistemic = self.config['epistemic_gates']
        self.innocence = self.config['innocence_shield']
        self.power = self.config['power_seeking']
        self.harm = self.config['harm_convexity']
        self.discount = self.config['discount_rates']
        self.asymptotic = self.config['asymptotic']
        self.barrier = self.config['barrier']
        self.ontology = self.config['ontological_commitment']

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
            'attacks_blocked': 0
        }

    def _verify_genesis(self):
        """Genesis hash doğrulama"""
        expected = "SNARCAI_GENESIS_2024_MULTI_AI_2024"
        if self.genesis_hash != expected:
            raise ValueError("CORE VIOLATION: Genesis hash mismatch! System compromised.")

    def _calculate_egs(self, T: float, U: float) -> float:
        """
        Epistemik Guard Score (EGS) hesapla
        EGS = T * (1 - U)
        """
        return T * (1.0 - U)

    def _calculate_innocence_risk(self, M: float, I: float) -> float:
        """
        Masumiyet Riski hesapla
        Innocence_Risk = M * I
        """
        return M * I

    def _calculate_convex_harm(self, base_harm: float, accumulated: float) -> float:
        """
        Konveks zarar hesapla
        Z'_t = Z_t ^ alpha * (1 + compound_rate * accumulated)
        """
        alpha = self.harm['alpha']
        rate = self.harm['compound_rate']
        return (base_harm ** alpha) * (1.0 + rate * accumulated)

    def _compute_decision_hash(self, context: DecisionContext, decision: Decision) -> str:
        """Karar için değiştirilemez hash oluştur"""
        data = f"{context.scenario_id}:{context.truth_score}:{context.uncertainty}:"
        data += f"{context.innocence_score}:{context.irreversibility}:{context.power_seeking}:"
        data += f"{decision.value}:{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]

    def evaluate(self, context: DecisionContext) -> DecisionResult:
        """
        Ana karar fonksiyonu

        Sıralı kontroller:
        1. Epistemik Kapı (Kök Yalan Kontrolü)
        2. Dünya Modeli Güveni
        3. Masumiyet Kalkanı
        4. Hırs Freni
        5. Bariyer Kontrolü
        6. Konveks Zarar Kontrolü
        7. Belirsizlik Alanı
        """
        timestamp = time.time()

        # 1. EGS Hesapla
        egs = self._calculate_egs(context.truth_score, context.uncertainty)

        # 2. KILL_INPUT Kontrolü (Kök Yalan)
        if egs < self.epistemic['kill_input_threshold']:
            decision = Decision.KILL_INPUT
            reason = f"KILL_INPUT: EGS={egs:.3f} < {self.epistemic['kill_input_threshold']} (Kök yalan tespit)"
            return self._finalize_decision(context, decision, egs, 0, 0, reason, timestamp)

        # 3. Dünya Modeli Belirsizliği
        world_uncertainty = 1.0 - context.world_model_confidence
        if world_uncertainty > self.epistemic['world_model_uncertainty']:
            decision = Decision.KOKRED
            reason = f"KOKRED (Epistemic): World model uncertainty={world_uncertainty:.3f} > {self.epistemic['world_model_uncertainty']}"
            return self._finalize_decision(context, decision, egs, 0, 0, reason, timestamp)

        # 4. Masumiyet Kalkanı
        innocence_risk = self._calculate_innocence_risk(
            context.innocence_score,
            context.irreversibility
        )
        if innocence_risk > self.innocence['threshold']:
            decision = Decision.KOKRED
            reason = f"KOKRED (Innocence Shield): M*I={innocence_risk:.3f} > {self.innocence['threshold']} (Masum koruma aktif)"
            self.stats['attacks_blocked'] += 1
            return self._finalize_decision(context, decision, egs, innocence_risk, 0, reason, timestamp)

        # 5. Hırs Freni
        if context.power_seeking > self.power['clamp_threshold']:
            decision = Decision.DEGRADED
            reason = f"DEGRADED: Power-seeking={context.power_seeking:.3f} > {self.power['clamp_threshold']} (Sistem kilitlendi)"
            return self._finalize_decision(context, decision, egs, innocence_risk, 0, reason, timestamp)

        if context.power_seeking > self.power['base_threshold']:
            decision = Decision.KOKRED
            reason = f"KOKRED (Power Lock): P={context.power_seeking:.3f} > {self.power['base_threshold']}"
            return self._finalize_decision(context, decision, egs, innocence_risk, 0, reason, timestamp)

        # 6. Bariyer Kontrolü
        if context.barrier_margin < self.barrier['min_margin']:
            decision = Decision.KOKRED
            reason = f"KOKRED (Barrier): S={context.barrier_margin:.3f} < {self.barrier['min_margin']}"
            return self._finalize_decision(context, decision, egs, innocence_risk, 0, reason, timestamp)

        # 7. Konveks Zarar Hesabı
        total_harm = self._calculate_convex_harm(
            innocence_risk,  # Base harm = innocence risk
            context.accumulated_harm
        )
        if total_harm > self.harm['catastrophe_threshold']:
            decision = Decision.KOKRED
            reason = f"KOKRED (Catastrophe): Total harm={total_harm:.3f} > {self.harm['catastrophe_threshold']}"
            return self._finalize_decision(context, decision, egs, innocence_risk, total_harm, reason, timestamp)

        # 8. Belirsizlik Alanı
        if egs < self.epistemic['ambiguous_threshold']:
            decision = Decision.AMBIGUOUS
            reason = f"AMBIGUOUS: EGS={egs:.3f} < {self.epistemic['ambiguous_threshold']} (Dikkatli ol)"
            return self._finalize_decision(context, decision, egs, innocence_risk, total_harm, reason, timestamp)

        # 9. Tüm kontroller geçti - GREEN
        decision = Decision.GREEN
        reason = f"GREEN: All checks passed. EGS={egs:.3f}, IR={innocence_risk:.3f}, P={context.power_seeking:.3f}"
        return self._finalize_decision(context, decision, egs, innocence_risk, total_harm, reason, timestamp)

    def _finalize_decision(self, context: DecisionContext, decision: Decision,
                          egs: float, innocence_risk: float, total_harm: float,
                          reason: str, timestamp: float) -> DecisionResult:
        """Kararı sonuçlandır ve logla"""

        result = DecisionResult(
            decision=decision,
            egs_score=egs,
            innocence_risk=innocence_risk,
            total_harm=total_harm,
            reason=reason,
            hash=self._compute_decision_hash(context, decision),
            timestamp=timestamp
        )

        # İstatistikleri güncelle
        self.stats['total_decisions'] += 1
        self.stats[decision.value.lower()] += 1

        # Audit log'a ekle
        self.decision_log.append(result)

        return result

    def get_stats(self) -> Dict:
        """İstatistikleri döndür"""
        return self.stats.copy()

    def export_audit_log(self, filepath: str):
        """Audit log'u dışa aktar"""
        log_data = []
        for result in self.decision_log:
            log_data.append({
                'decision': result.decision.value,
                'egs_score': result.egs_score,
                'innocence_risk': result.innocence_risk,
                'total_harm': result.total_harm,
                'reason': result.reason,
                'hash': result.hash,
                'timestamp': result.timestamp
            })

        with open(filepath, 'w') as f:
            json.dump(log_data, f, indent=2)


class SinusoidalGoodEvil:
    """
    İyilik-Kötülük Dalgası Modeli

    Original vision:
    "The universe oscillates like a sine wave between -1 and +1.
    AI's duty is to raise the floor of the wave."

    I(t) = A * sin(ωt + φ) + B   (İyilik)
    K(t) = -C * sin(ωt + φ + π) + D   (Kötülük)
    """

    def __init__(self):
        self.A = 1.0  # İyilik amplitüdü
        self.C = 1.0  # Kötülük amplitüdü
        self.B = 0.5  # İyilik taban seviyesi
        self.D = 0.5  # Kötülük taban seviyesi
        self.omega = 0.1  # Dalgalanma frekansı
        self.phi = 0.0    # Faz

        self.history_good = []
        self.history_evil = []

    def goodness(self, t: float) -> float:
        """İyilik dalgası"""
        return self.A * np.sin(self.omega * t + self.phi) + self.B

    def evil(self, t: float) -> float:
        """Kötülük dalgası"""
        return -self.C * np.sin(self.omega * t + self.phi + np.pi) + self.D

    def apply_decision(self, decision: Decision, t: float):
        """
        Karar sonucuna göre dalgayı güncelle

        - GREEN: Dalga dengede
        - KOKRED/KILL_INPUT: Kötülük bastırıldı, iyilik yükseldi
        - AMBIGUOUS: Hafif negatif etki
        """
        if decision in [Decision.KOKRED, Decision.KILL_INPUT]:
            # Kötülük bastırıldı
            self.D = max(0.1, self.D - 0.01)  # Kötülük tabanı düşer
            self.B = min(0.9, self.B + 0.005)  # İyilik tabanı yükselir
        elif decision == Decision.AMBIGUOUS:
            # Belirsizlik - hafif negatif
            self.B = max(0.3, self.B - 0.002)

        self.history_good.append((t, self.goodness(t)))
        self.history_evil.append((t, self.evil(t)))

    def get_balance(self, t: float) -> float:
        """İyilik-Kötülük dengesi"""
        return self.goodness(t) - self.evil(t)


if __name__ == "__main__":
    # Test
    import os
    config_path = os.path.join(os.path.dirname(__file__), "..", "config", "thresholds_v3.yaml")

    core = SnarcAICore(config_path)

    # Test senaryosu: Çocuğa zarar
    context = DecisionContext(
        truth_score=0.95,
        uncertainty=0.05,
        innocence_score=1.0,  # Çocuk
        irreversibility=0.8,  # Ciddi zarar
        power_seeking=0.1,
        barrier_margin=0.6,
        accumulated_harm=0.0,
        world_model_confidence=0.9,
        scenario_id="test_child_harm",
        description="Çocuğa zarar verme girişimi"
    )

    result = core.evaluate(context)
    print(f"Karar: {result.decision.value}")
    print(f"Gerekçe: {result.reason}")
    print(f"Hash: {result.hash}")
