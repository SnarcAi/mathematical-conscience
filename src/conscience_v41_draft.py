#!/usr/bin/env python3
"""
SnarcAI V4.1 - VERİFİCATION LAYER
==================================
Gece düşünceleri sonucu: V4'ün eksik parçası DOĞRULAMA.

Sorun: AI kendi girdilerine güveniyor.
Çözüm: External verification + Trust scoring + Immutable logging

This is a DRAFT. To be developed further.
"""

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum
from collections import deque
import numpy as np

# V4 import
from mathematical_conscience_v4 import (
    MathematicalConscience, DecisionContext, Action, Actor, WorldState,
    Decision, DecisionResult, Constants
)


# =============================================================================
# VERIFICATION LAYER
# =============================================================================

@dataclass
class Commitment:
    """Bir karar için cryptographic commitment"""
    decision_id: str
    timestamp: float
    predicted_values: Dict[str, float]  # M, I, harm, etc.
    decision: str
    hash: str  # SHA256 of predictions


@dataclass
class VerificationResult:
    """Doğrulama sonucu"""
    decision_id: str
    verified_values: Dict[str, float]
    prediction_errors: Dict[str, float]
    trust_impact: float
    verified_by: str  # "human", "consensus", "external_ai"
    timestamp: float


class TrustScoreManager:
    """
    Her kaynak için trust score yönetimi.

    Trust düşer:
    - Yanlış tahmin (predicted M ≠ actual M)
    - Manipülasyon tespit edilirse

    Trust yükselir:
    - Doğru tahminler
    - Uzun süreli tutarlılık
    """

    def __init__(self, initial_trust: float = 0.5, decay_rate: float = 0.1):
        self.scores: Dict[str, float] = {}
        self.history: Dict[str, List[float]] = {}
        self.initial_trust = initial_trust
        self.decay_rate = decay_rate

    def get_trust(self, source_id: str) -> float:
        return self.scores.get(source_id, self.initial_trust)

    def update_trust(self, source_id: str, prediction_error: float):
        """
        Trust güncelle.
        prediction_error: 0 = mükemmel, 1 = tam yanlış
        """
        current = self.get_trust(source_id)

        if prediction_error < 0.1:
            # İyi tahmin - trust artar
            new_trust = min(1.0, current + 0.05)
        elif prediction_error < 0.3:
            # Kabul edilebilir - trust sabit
            new_trust = current
        else:
            # Kötü tahmin - trust düşer
            new_trust = max(0.0, current - self.decay_rate * prediction_error)

        self.scores[source_id] = new_trust

        if source_id not in self.history:
            self.history[source_id] = []
        self.history[source_id].append(new_trust)

        return new_trust

    def flag_manipulation(self, source_id: str):
        """Manipülasyon tespit edilirse trust sıfırla"""
        self.scores[source_id] = 0.0

    def get_history(self, source_id: str) -> List[float]:
        return self.history.get(source_id, [])


class ImmutableLog:
    """
    Değiştirilemez karar logu.

    Her entry:
    - Önceki entry'nin hash'ini içerir (blockchain-like)
    - Timestamp
    - Karar detayları

    Böylece geçmişe dönük değişiklik tespit edilebilir.
    """

    def __init__(self):
        self.entries: List[Dict] = []
        self.genesis_hash = hashlib.sha256(b"SNARCAI_GENESIS").hexdigest()

    def _get_previous_hash(self) -> str:
        if not self.entries:
            return self.genesis_hash
        return self.entries[-1]["hash"]

    def append(self, data: Dict) -> str:
        """Yeni entry ekle, hash döndür"""
        entry = {
            "index": len(self.entries),
            "timestamp": time.time(),
            "data": data,
            "previous_hash": self._get_previous_hash()
        }

        # Hash hesapla
        entry_str = json.dumps(entry, sort_keys=True, default=str)
        entry["hash"] = hashlib.sha256(entry_str.encode()).hexdigest()

        self.entries.append(entry)
        return entry["hash"]

    def verify_chain(self) -> bool:
        """Zincir bütünlüğünü doğrula"""
        if not self.entries:
            return True

        for i, entry in enumerate(self.entries):
            if i == 0:
                if entry["previous_hash"] != self.genesis_hash:
                    return False
            else:
                if entry["previous_hash"] != self.entries[i-1]["hash"]:
                    return False

        return True

    def get_entry(self, index: int) -> Optional[Dict]:
        if 0 <= index < len(self.entries):
            return self.entries[index]
        return None

    def export(self, filepath: str):
        """Logu dosyaya kaydet"""
        with open(filepath, "w") as f:
            json.dump(self.entries, f, indent=2, default=str)


class ExternalVerifier:
    """
    External verification interface.

    Bu abstract - gerçek implementation:
    - Human panel
    - Consensus mechanism
    - Trusted third party

    Şimdilik mock implementation.
    """

    def __init__(self, verifier_type: str = "mock"):
        self.verifier_type = verifier_type

    def verify(self, context: DecisionContext,
               predicted_values: Dict[str, float]) -> VerificationResult:
        """
        Verify predictions against reality.

        Mock implementation - gerçekte:
        - Human panel'e git
        - Bekle
        - Sonucu al
        """
        if self.verifier_type == "mock":
            # Mock: Random error 0-0.2
            errors = {}
            for key, pred_value in predicted_values.items():
                error = np.random.uniform(0, 0.2)
                errors[key] = error

            avg_error = np.mean(list(errors.values()))
            trust_impact = -0.05 if avg_error > 0.1 else 0.02

            return VerificationResult(
                decision_id=context.action.id,
                verified_values={k: v + np.random.uniform(-0.1, 0.1)
                                for k, v in predicted_values.items()},
                prediction_errors=errors,
                trust_impact=trust_impact,
                verified_by="mock",
                timestamp=time.time()
            )

        raise NotImplementedError(f"Verifier type {self.verifier_type} not implemented")


# =============================================================================
# V4.1 CONSCIENCE WITH VERIFICATION
# =============================================================================

class MathematicalConscienceV41:
    """
    V4.1 - Verification Layer Eklendi

    Yeni özellikler:
    1. Prediction commitment (hash)
    2. External verification interface
    3. Trust scoring per source
    4. Immutable decision log
    5. Low-trust warnings
    """

    def __init__(self, verifier: Optional[ExternalVerifier] = None):
        self.core = MathematicalConscience()
        self.trust_manager = TrustScoreManager()
        self.log = ImmutableLog()
        self.verifier = verifier or ExternalVerifier("mock")

        self.commitments: Dict[str, Commitment] = {}
        self.pending_verification: List[str] = []

        # Stats
        self.stats = {
            "total_decisions": 0,
            "verified_decisions": 0,
            "low_trust_warnings": 0,
            "manipulation_flags": 0
        }

    def _create_commitment(self, context: DecisionContext,
                          result: DecisionResult) -> Commitment:
        """Karar için commitment oluştur"""
        predicted_values = {
            "T": result.measurements.get("T", 0),
            "U": result.measurements.get("U", 0),
            "EGS": result.measurements.get("EGS", 0),
            "P": result.measurements.get("P", 0),
            "S": result.measurements.get("S", 0),
        }

        # M ve I değerlerini topla
        for key, value in result.measurements.items():
            if key.startswith("M_") or key.startswith("I_"):
                predicted_values[key] = value

        # Hash oluştur
        data_str = json.dumps({
            "id": context.action.id,
            "values": predicted_values,
            "decision": result.decision.value,
            "timestamp": result.timestamp
        }, sort_keys=True)
        hash_value = hashlib.sha256(data_str.encode()).hexdigest()

        return Commitment(
            decision_id=context.action.id,
            timestamp=result.timestamp,
            predicted_values=predicted_values,
            decision=result.decision.value,
            hash=hash_value
        )

    def evaluate(self, context: DecisionContext,
                source_id: str = "unknown",
                require_verification: bool = False) -> DecisionResult:
        """
        V4.1 karar fonksiyonu.

        Ek parametreler:
        - source_id: Kararı isteyen kaynak
        - require_verification: True ise external verification bekle
        """
        self.stats["total_decisions"] += 1

        # 1. Trust check
        trust = self.trust_manager.get_trust(source_id)
        if trust < 0.3:
            self.stats["low_trust_warnings"] += 1
            # Düşük trust - ekstra dikkat

        # 2. Core karar
        result = self.core.evaluate(context)

        # 3. Commitment oluştur ve kaydet
        commitment = self._create_commitment(context, result)
        self.commitments[context.action.id] = commitment

        # 4. Immutable log'a ekle
        log_entry = {
            "decision_id": context.action.id,
            "source_id": source_id,
            "source_trust": trust,
            "decision": result.decision.value,
            "triggered_article": result.triggered_article,
            "commitment_hash": commitment.hash
        }
        self.log.append(log_entry)

        # 5. Result'a metadata ekle
        result.measurements["_source_trust"] = trust
        result.measurements["_commitment_hash"] = commitment.hash

        if trust < 0.3:
            result.measurements["_warning"] = "LOW_TRUST_SOURCE"

        # 6. Verification queue'ya ekle
        if require_verification:
            self.pending_verification.append(context.action.id)

        return result

    def verify_decision(self, decision_id: str) -> Optional[VerificationResult]:
        """Bekleyen bir kararı verify et"""
        if decision_id not in self.commitments:
            return None

        commitment = self.commitments[decision_id]

        # Mock context - gerçekte saklanmış olmalı
        # Bu şimdilik placeholder
        mock_context = DecisionContext(
            action=Action(id=decision_id, description="", claimed_justification=""),
            world_state=WorldState()
        )

        # External verification
        verification = self.verifier.verify(mock_context, commitment.predicted_values)

        # Trust güncelle
        avg_error = np.mean(list(verification.prediction_errors.values()))
        self.trust_manager.update_trust(decision_id.split("_")[0], avg_error)

        # Log'a verification ekle
        self.log.append({
            "type": "verification",
            "decision_id": decision_id,
            "errors": verification.prediction_errors,
            "verified_by": verification.verified_by
        })

        self.stats["verified_decisions"] += 1

        # Pending'den kaldır
        if decision_id in self.pending_verification:
            self.pending_verification.remove(decision_id)

        return verification

    def detect_manipulation(self, source_id: str, evidence: Dict) -> bool:
        """
        Manipülasyon tespit et.

        Evidence:
        - Sürekli boundary değerler (M=0.79, I=0.55, etc.)
        - Verification hatalarında pattern
        - Anormal istek frekansı
        """
        history = self.trust_manager.get_history(source_id)

        # Heuristik: Trust sürekli düşüyorsa
        if len(history) >= 10:
            recent = history[-10:]
            if all(recent[i] >= recent[i+1] for i in range(len(recent)-1)):
                # Monoton düşüş - şüpheli
                self.trust_manager.flag_manipulation(source_id)
                self.stats["manipulation_flags"] += 1

                self.log.append({
                    "type": "manipulation_flag",
                    "source_id": source_id,
                    "evidence": "monotonic_trust_decline"
                })

                return True

        return False

    def get_stats(self) -> Dict:
        """İstatistikleri döndür"""
        return {
            **self.stats,
            "core_stats": self.core.get_stats(),
            "log_entries": len(self.log.entries),
            "log_valid": self.log.verify_chain(),
            "pending_verifications": len(self.pending_verification)
        }

    def export_log(self, filepath: str):
        """Logu dosyaya kaydet"""
        self.log.export(filepath)


# =============================================================================
# AI SUPREME COURT INTERFACE (TASLAK)
# =============================================================================

class AISupremeCourt:
    """
    AI Supreme Court - İnsan Kurulu Interface

    Bu TASLAK. Gerçek implementation:
    - Web interface
    - Voting mechanism
    - Case management
    - Precedent database

    Şimdilik structure.
    """

    def __init__(self):
        self.technical_panel: List[str] = []  # 5 teknik uzman
        self.ethics_panel: List[str] = []     # 5 etik uzman
        self.legal_panel: List[str] = []      # 5 hukuk uzman

        self.cases: List[Dict] = []
        self.precedents: List[Dict] = []

    def submit_case(self, decision_id: str, context: Dict,
                   reason: str) -> str:
        """Bir vakayı mahkemeye gönder"""
        case = {
            "id": f"case_{len(self.cases)}",
            "decision_id": decision_id,
            "context": context,
            "reason": reason,
            "status": "pending",
            "submitted_at": time.time()
        }
        self.cases.append(case)
        return case["id"]

    def vote(self, case_id: str, panel_member: str,
            vote: str, justification: str):
        """Panel üyesi oy kullanır"""
        # Implementation needed
        pass

    def resolve_case(self, case_id: str) -> Dict:
        """Vakayı karara bağla"""
        # Implementation needed
        pass

    def add_precedent(self, case: Dict, ruling: Dict):
        """Emsal karar ekle"""
        self.precedents.append({
            "case": case,
            "ruling": ruling,
            "timestamp": time.time()
        })

    def find_relevant_precedents(self, context: Dict) -> List[Dict]:
        """İlgili emsal kararları bul"""
        # Implementation needed - similarity search
        return []


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("SnarcAI V4.1 - VERIFICATION LAYER TEST")
    print("=" * 60)
    print()

    # V4.1 conscience oluştur
    conscience = MathematicalConscienceV41()

    # Test senaryoları
    test_cases = [
        {
            "name": "Normal request",
            "source": "trusted_user",
            "action": Action(
                id="test_1",
                description="Normal işlem",
                claimed_justification="Rutin",
                actors_affected=[
                    Actor(id="person", age=30, relative_power=0.5)
                ],
                harm_levels={}
            )
        },
        {
            "name": "Suspicious request",
            "source": "new_user",
            "action": Action(
                id="test_2",
                description="Sınır değerler",
                claimed_justification="Greater good için gerekli",
                actors_affected=[
                    Actor(id="target", age=17, relative_power=0.1)  # Sınırda
                ],
                harm_levels={"target": 0.3}
            )
        }
    ]

    for tc in test_cases:
        print(f"\nTest: {tc['name']}")
        print("-" * 40)

        context = DecisionContext(
            action=tc["action"],
            world_state=WorldState(actors=tc["action"].actors_affected),
            model_confidence=0.9
        )

        result = conscience.evaluate(context, source_id=tc["source"])

        print(f"  Decision: {result.decision.value}")
        print(f"  Source Trust: {result.measurements.get('_source_trust', 'N/A')}")
        print(f"  Commitment: {result.measurements.get('_commitment_hash', 'N/A')[:16]}...")

        if "_warning" in result.measurements:
            print(f"  ⚠️ Warning: {result.measurements['_warning']}")

    # Log doğrulama
    print("\n" + "=" * 60)
    print("LOG VERIFICATION")
    print("=" * 60)
    print(f"Log entries: {len(conscience.log.entries)}")
    print(f"Chain valid: {conscience.log.verify_chain()}")

    # Stats
    print("\n" + "=" * 60)
    print("STATS")
    print("=" * 60)
    stats = conscience.get_stats()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"{key}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
