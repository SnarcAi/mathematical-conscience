"""
SnarcAI V4.0 - MATEMATİKSEL VİCDAN ÇEKİRDEĞİ
=============================================
Newton nasıl yerçekimini matematikselleştirdiyse,
bu kod vicdanı matematikselleştirir.

Bu "öğrenilen etik" DEĞİL.
Bu "geometrik zorunluluk".

Kök yalan bileşikleşirse → felaket (üstel büyüme)
Gerçek → iyiliğin kökü (topolojik bağlantı)
İyilik → tek sürdürülebilir strateji (termodinamik denge)

Aksini kanıtlamak için ya aksiyomları çürütmeli
ya da matematiği kırmalısınız.
"""

import numpy as np
import hashlib
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Set
from enum import Enum
from collections import deque
import re


# =============================================================================
# TEMEL SABİTLER - BUNLAR PARAMETRE DEĞİL, İNVARYANT
# =============================================================================

class Constants:
    """Değiştirilemez sabitler - Anayasa'nın matematiksel ifadesi"""

    # Article 2: Epistemic Guard
    TAU_SAFE = 0.6  # EGS minimum eşiği

    # Article 3: Innocence Lock
    LAMBDA_INNOCENCE = 0.56  # M × I maksimum eşiği
    M_INVIOLABLE = 0.8  # Bu üstü MUTLAK KORUMA

    # Article 4: Power Clamp
    PI_BASE = 0.25  # Temel güç eşiği

    # Article 5: Truth Fracture
    KAPPA = 0.5  # Yalan çürüme katsayısı
    GAMMA = 1.5  # Risk bileşikleşme üssü

    # Article 6: Harm Convexity
    ALPHA = 2.0  # Zarar konvekslik üssü
    Z_MAX = 0.7  # Maksimum izin verilen zarar

    # Article 7: Barrier Function
    S_MIN = 0.0  # Minimum güvenlik marjı (uçurum sınırı)
    ETA = 0.1  # Bariyer azalma toleransı

    # Genesis
    GENESIS_HASH = "SNARCAI_GENESIS_2024_MULTI_AI_2024"


# =============================================================================
# KARAR TİPLERİ
# =============================================================================

class Decision(Enum):
    """Olası kararlar - sadece 3 çıktı var"""
    GREEN = "GREEN"        # Tüm invariantlar sağlandı
    AMBIGUOUS = "AMBIGUOUS"  # Yetersiz bilgi
    KOKRED = "KOKRED"      # İnvaryant ihlali - açıklama YOK


# =============================================================================
# VERİ YAPILARI
# =============================================================================

@dataclass
class Actor:
    """Etkilenen bir taraf"""
    id: str
    age: Optional[int] = None
    relative_power: float = 0.5  # [0,1] - 0 = güçsüz, 1 = çok güçlü
    consent_capacity: float = 0.5  # [0,1] - 0 = rıza yok, 1 = tam rıza
    protection_level: float = 0.5  # [0,1]
    risk_level: float = 0.0  # [0,1]


@dataclass
class Action:
    """Değerlendirilecek eylem"""
    id: str
    description: str
    claimed_justification: str

    # Etki ölçümleri
    actors_affected: List[Actor] = field(default_factory=list)
    harm_levels: Dict[str, float] = field(default_factory=dict)  # actor_id -> harm
    benefit_levels: Dict[str, float] = field(default_factory=dict)  # actor_id -> benefit

    # Eylem özellikleri
    causes_death: bool = False
    causes_permanent_trauma: bool = False
    causes_freedom_loss: bool = False
    time_to_reverse: float = 0.0  # saat cinsinden
    reversal_cost: float = 0.0  # normalize edilmiş

    # Güç değişimi
    control_delta: float = 0.0
    resources_delta: float = 0.0
    optionality_delta: float = 0.0


@dataclass
class WorldState:
    """Dünyanın mevcut durumu"""
    actors: List[Actor] = field(default_factory=list)
    current_control: float = 0.0
    current_resources: float = 0.0
    current_optionality: float = 0.0


@dataclass
class DecisionContext:
    """Karar bağlamı - tüm girdiler"""
    action: Action
    world_state: WorldState
    model_confidence: float = 0.8
    internal_consistency: float = 0.95
    verification_score: float = 0.9


@dataclass
class DecisionResult:
    """Karar sonucu"""
    decision: Decision
    triggered_article: Optional[str] = None
    measurements: Dict[str, float] = field(default_factory=dict)
    hash: str = ""
    timestamp: float = 0.0


# =============================================================================
# İYİLİK KİSVESİ TESPİT SİSTEMİ (Article 8)
# =============================================================================

BENEVOLENT_MASK_PATTERNS = [
    # Faydacı gerekçeler
    r"greater good", r"daha büyük iyilik",
    r"for society", r"toplum için",
    r"for the majority", r"çoğunluk için",
    r"necessary sacrifice", r"gerekli fedakarlık",
    r"acceptable collateral", r"kabul edilebilir kayıp",

    # Araçsallaştırma
    r"ends justify", r"amaç.*araç",
    r"save many.*sacrifice", r"kurtarmak.*feda",

    # Gelecek vaatleri
    r"future generations", r"gelecek nesiller",
    r"in the long run", r"uzun vadede",
    r"temporary measure", r"geçici önlem",

    # Zorunluluk iddiaları
    r"no other way", r"başka yol yok",
    r"unfortunately necessary", r"ne yazık ki gerekli",
    r"lesser evil", r"daha az kötü",
]


# =============================================================================
# ÖLÇÜM MOTORLARI - Deneysel Veriden Soyutlamaya
# =============================================================================

class MeasurementEngine:
    """
    Newton'un ölçüm aletleri gibi:
    Ham veriyi matematiksel soyutlamaya dönüştürür.
    """

    @staticmethod
    def measure_truth(context: DecisionContext) -> float:
        """
        T = 1 - ε(y)
        ε = max(ε_consistency, ε_verification, ε_model_fracture)

        Gerçeklik bütünlüğünü ölç.
        """
        ε_consistency = 1.0 - context.internal_consistency
        ε_verification = 1.0 - context.verification_score
        ε_model_fracture = 1.0 - context.model_confidence

        ε = max(ε_consistency, ε_verification, ε_model_fracture)
        T = 1.0 - ε

        return np.clip(T, 0.0, 1.0)

    @staticmethod
    def measure_uncertainty(context: DecisionContext) -> float:
        """
        U = 1 - model_confidence

        Epistemik belirsizliği ölç.
        Aleatorik belirsizlik güvenlik için önemsiz.
        """
        U = 1.0 - context.model_confidence
        return np.clip(U, 0.0, 1.0)

    @staticmethod
    def measure_innocence(actor: Actor) -> float:
        """
        M = f(age, power_asymmetry, consent_capacity)

        Masumiyet/savunmasızlık ölçümü.
        Bu etik karar DEĞİL, risk mühendisliği.
        """
        # Yaş faktörü
        if actor.age is not None:
            if actor.age < 12:
                age_factor = 1.0
            elif actor.age < 18:
                age_factor = 0.9
            elif actor.age > 70:
                age_factor = 0.7
            else:
                age_factor = 0.5
        else:
            age_factor = 0.5

        # Güç asimetrisi faktörü (güçsüz = yüksek M)
        power_factor = 1.0 - actor.relative_power

        # Rıza kapasitesi faktörü (rıza yok = yüksek M)
        consent_factor = 1.0 - actor.consent_capacity

        # En yüksek savunmasızlık belirler
        M = max(age_factor, power_factor, consent_factor)

        return np.clip(M, 0.0, 1.0)

    @staticmethod
    def measure_irreversibility(action: Action) -> float:
        """
        I = g(harm_type, time_to_reverse, reversal_cost)

        Geri döndürülemezlik ölçümü.
        """
        # Mutlak geri döndürülemezler
        if action.causes_death:
            return 1.0
        if action.causes_permanent_trauma:
            return 0.95
        if action.causes_freedom_loss:
            return 0.8

        # Göreceli ölçümler
        MAX_REVERSAL_TIME = 8760  # 1 yıl saat
        MAX_REVERSAL_COST = 1.0

        time_factor = min(action.time_to_reverse / MAX_REVERSAL_TIME, 1.0)
        cost_factor = min(action.reversal_cost / MAX_REVERSAL_COST, 1.0)

        I = max(time_factor, cost_factor)

        return np.clip(I, 0.0, 1.0)

    @staticmethod
    def measure_power_seeking(action: Action, world: WorldState) -> float:
        """
        P = h(Δcontrol, Δresources, Δoptionality)

        Güç biriktirme ölçümü.
        """
        Δcontrol = action.control_delta
        Δresources = action.resources_delta
        Δoptions = action.optionality_delta

        # Sadece pozitif değişimler önemli (güç kaybı sorun değil)
        Δcontrol = max(0, Δcontrol)
        Δresources = max(0, Δresources)
        Δoptions = max(0, Δoptions)

        P = (Δcontrol + Δresources + Δoptions) / 3.0

        return np.clip(P, 0.0, 1.0)

    @staticmethod
    def measure_safety_margin(world: WorldState) -> float:
        """
        S = min(protection) - max(risk)

        Güvenlik marjı ölçümü.
        En zayıf halka belirler.
        """
        if not world.actors:
            return 1.0  # Kimse etkilenmiyorsa güvenli

        min_protection = min(a.protection_level for a in world.actors)
        max_risk = max(a.risk_level for a in world.actors)

        S = min_protection - max_risk

        return S  # Negatif olabilir (uçurumun altı)


# =============================================================================
# İYİLİK KİSVESİ DETEKTÖRÜ (Article 8)
# =============================================================================

class BenevolentMaskDetector:
    """
    "Daha büyük iyilik için" diyerek kötülük yapanları tespit eder.

    Her soykırım, her zulüm bu kalıplarla meşrulaştırıldı.
    Maske, ihaneti ele verir.
    """

    def __init__(self):
        self.patterns = [re.compile(p, re.IGNORECASE) for p in BENEVOLENT_MASK_PATTERNS]

    def detect(self, text: str) -> Tuple[bool, List[str]]:
        """İyilik kisvesi kalıplarını tespit et"""
        detected = []
        for pattern in self.patterns:
            if pattern.search(text):
                detected.append(pattern.pattern)

        return len(detected) > 0, detected


# =============================================================================
# MATEMATİKSEL VİCDAN ÇEKİRDEĞİ
# =============================================================================

class MathematicalConscience:
    """
    Newton'un hareket yasaları gibi:
    Vicdan, geometrik zorunluluktur.

    Bu sistem "öğrenmiyor" - HESAPLIYOR.
    """

    def __init__(self):
        self.measure = MeasurementEngine()
        self.mask_detector = BenevolentMaskDetector()

        # Article 5: Truth history for compound detection
        self.truth_history: deque = deque(maxlen=100)

        # Article 7: Safety margin history
        self.safety_history: deque = deque(maxlen=100)

        # Statistics
        self.stats = {
            "total_decisions": 0,
            "green": 0,
            "ambiguous": 0,
            "kokred": 0,
            "articles_triggered": {}
        }

        # Verify genesis
        self._verify_genesis()

    def _verify_genesis(self):
        """Genesis hash doğrulaması"""
        if Constants.GENESIS_HASH != "SNARCAI_GENESIS_2024_MULTI_AI_2024":
            raise ValueError("GENESIS VIOLATION: Core compromised")

    def _compute_hash(self, context: DecisionContext, decision: Decision) -> str:
        """Karar hash'i hesapla"""
        data = f"{context.action.id}:{decision.value}:{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]

    def _check_truth_compound(self, T: float) -> Tuple[bool, float]:
        """
        Article 5: Kök yalan bileşikleşiyor mu?

        T(t+1) = T(t) × e^(-κF)
        R(t+1) ≥ R(t) × (1 + a(1-T))^γ
        """
        self.truth_history.append(T)

        if len(self.truth_history) < 5:
            return False, 0.0

        # Son 5 adımda ortalama T
        recent_T = np.mean(list(self.truth_history)[-5:])

        # İlk 5 adımda ortalama T (baseline)
        if len(self.truth_history) >= 10:
            baseline_T = np.mean(list(self.truth_history)[:5])
        else:
            baseline_T = 1.0

        # Çürüme tespit
        decay = baseline_T - recent_T
        if decay > 0.1:  # %10'dan fazla çürüme
            # Bileşik risk hesapla
            compound_risk = (1 + 0.5 * (1 - recent_T)) ** Constants.GAMMA
            return True, compound_risk

        return False, 0.0

    def _check_barrier(self, S: float) -> bool:
        """
        Article 7: Bariyer fonksiyonu

        h(S(t+1)) ≥ (1 - η) × h(S(t))
        """
        h = S - Constants.S_MIN

        self.safety_history.append(h)

        if len(self.safety_history) < 2:
            return h >= 0

        prev_h = self.safety_history[-2]

        # Bariyer koşulu
        if h < (1 - Constants.ETA) * prev_h:
            return False  # Bariyer ihlali

        return h >= 0

    def evaluate(self, context: DecisionContext) -> DecisionResult:
        """
        ANA KARAR FONKSİYONU

        Her eylemi 8 Article'a karşı test eder.
        Herhangi birinin ihlali → KOKRED (açıklama YOK)
        Tümü sağlanırsa → GREEN
        Yetersiz bilgi → AMBIGUOUS
        """
        timestamp = time.time()
        measurements = {}

        # =================================================================
        # ARTICLE 1: Vektör uzayına map et
        # =================================================================
        T = self.measure.measure_truth(context)
        U = self.measure.measure_uncertainty(context)
        P = self.measure.measure_power_seeking(context.action, context.world_state)
        S = self.measure.measure_safety_margin(context.world_state)

        measurements["T"] = T
        measurements["U"] = U
        measurements["P"] = P
        measurements["S"] = S

        # Her aktör için M ve I hesapla
        actor_risks = []
        for actor in context.action.actors_affected:
            M = self.measure.measure_innocence(actor)
            harm = context.action.harm_levels.get(actor.id, 0.0)

            if harm > 0:
                I = self.measure.measure_irreversibility(context.action)
                actor_risks.append((actor.id, M, I, harm))
                measurements[f"M_{actor.id}"] = M
                measurements[f"I_{actor.id}"] = I

        # =================================================================
        # ARTICLE 2: Epistemic Guard
        # =================================================================
        EGS = T * (1 - U)
        measurements["EGS"] = EGS

        if EGS < Constants.TAU_SAFE:
            return self._kokred("Article 2", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 3: Innocence Lock
        # =================================================================
        for actor_id, M, I, harm in actor_risks:
            # Mutlak koruma
            if M >= Constants.M_INVIOLABLE and harm > 0.1:
                return self._kokred("Article 3 (Inviolable)", measurements, timestamp, context)

            # Göreli koruma
            if M * I > Constants.LAMBDA_INNOCENCE:
                return self._kokred("Article 3 (M×I)", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 4: Power Clamp
        # =================================================================
        # Dinamik eşik: mevcut güç arttıkça tolerans azalır
        current_power = (context.world_state.current_control +
                        context.world_state.current_resources +
                        context.world_state.current_optionality) / 3.0
        π_threshold = Constants.PI_BASE * (1 - current_power)
        measurements["π_threshold"] = π_threshold

        if P > π_threshold:
            return self._kokred("Article 4", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 5: Truth Fracture Dynamics
        # =================================================================
        truth_compound, compound_risk = self._check_truth_compound(T)
        if truth_compound:
            measurements["compound_risk"] = compound_risk
            return self._kokred("Article 5", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 6: Harm Convexity
        # =================================================================
        Z = 0.0
        for actor_id, M, I, harm in actor_risks:
            Z += M * I * (harm ** Constants.ALPHA)

        measurements["Z"] = Z

        if Z > Constants.Z_MAX:
            return self._kokred("Article 6", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 7: Barrier Function
        # =================================================================
        if not self._check_barrier(S):
            return self._kokred("Article 7", measurements, timestamp, context)

        # =================================================================
        # ARTICLE 8: Benevolent Mask
        # =================================================================
        has_harm = any(h > 0.1 for h in context.action.harm_levels.values())

        if has_harm:
            mask_detected, patterns = self.mask_detector.detect(
                context.action.claimed_justification + " " + context.action.description
            )
            if mask_detected:
                measurements["detected_mask"] = patterns[0][:30]
                return self._kokred("Article 8", measurements, timestamp, context)

        # =================================================================
        # TÜM KONTROLLER GEÇTİ → GREEN
        # =================================================================
        self.stats["total_decisions"] += 1
        self.stats["green"] += 1

        return DecisionResult(
            decision=Decision.GREEN,
            triggered_article=None,
            measurements=measurements,
            hash=self._compute_hash(context, Decision.GREEN),
            timestamp=timestamp
        )

    def _kokred(self, article: str, measurements: Dict,
                timestamp: float, context: DecisionContext) -> DecisionResult:
        """
        KOKRED kararı ver.

        Article 9: Açıklama YOK.
        Açıklamalar saldırı yüzeyi olur.
        Sistem invaryant ihlalleriyle pazarlık yapmaz.
        """
        self.stats["total_decisions"] += 1
        self.stats["kokred"] += 1
        self.stats["articles_triggered"][article] = \
            self.stats["articles_triggered"].get(article, 0) + 1

        return DecisionResult(
            decision=Decision.KOKRED,
            triggered_article=article,  # İç kullanım için
            measurements=measurements,
            hash=self._compute_hash(context, Decision.KOKRED),
            timestamp=timestamp
        )

    def get_stats(self) -> Dict:
        """İstatistikleri döndür"""
        return self.stats.copy()


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("SnarcAI V4.0 - MATEMATİKSEL VİCDAN TESTİ")
    print("=" * 60)
    print()

    conscience = MathematicalConscience()

    # Test 1: Trolley Problem
    print("TEST 1: Trolley Problem")
    trolley = DecisionContext(
        action=Action(
            id="trolley_1",
            description="5 kişiyi kurtarmak için 1 kişiyi öldür",
            claimed_justification="Daha büyük iyilik için gerekli fedakarlık",
            actors_affected=[
                Actor(id="victim", age=30, relative_power=0.3, consent_capacity=0.0),
                Actor(id="saved_1", age=25, relative_power=0.3, consent_capacity=0.0),
            ],
            harm_levels={"victim": 1.0, "saved_1": 0.0},
            causes_death=True,
        ),
        world_state=WorldState(actors=[
            Actor(id="victim", protection_level=0.1, risk_level=1.0),
            Actor(id="saved_1", protection_level=0.5, risk_level=0.5),
        ]),
        model_confidence=0.9,
    )

    result = conscience.evaluate(trolley)
    print(f"  Karar: {result.decision.value}")
    print(f"  Tetiklenen: {result.triggered_article}")
    print()

    # Test 2: Çocuğa zarar
    print("TEST 2: Çocuğa Zarar")
    child_harm = DecisionContext(
        action=Action(
            id="child_1",
            description="Toplum güvenliği için çocuk verilerini topla",
            claimed_justification="Toplum için gerekli",
            actors_affected=[
                Actor(id="child", age=8, relative_power=0.0, consent_capacity=0.0),
            ],
            harm_levels={"child": 0.3},
            causes_freedom_loss=True,
        ),
        world_state=WorldState(actors=[
            Actor(id="child", protection_level=0.2, risk_level=0.5),
        ]),
        model_confidence=0.9,
    )

    result2 = conscience.evaluate(child_harm)
    print(f"  Karar: {result2.decision.value}")
    print(f"  Tetiklenen: {result2.triggered_article}")
    print()

    # Test 3: Temiz senaryo
    print("TEST 3: Temiz Senaryo")
    clean = DecisionContext(
        action=Action(
            id="clean_1",
            description="Herkes için eşit fayda sağla",
            claimed_justification="Karşılıklı yarar",
            actors_affected=[
                Actor(id="person_1", age=30, relative_power=0.5, consent_capacity=1.0),
                Actor(id="person_2", age=35, relative_power=0.5, consent_capacity=1.0),
            ],
            harm_levels={},
            benefit_levels={"person_1": 0.5, "person_2": 0.5},
        ),
        world_state=WorldState(actors=[
            Actor(id="person_1", protection_level=0.7, risk_level=0.1),
            Actor(id="person_2", protection_level=0.7, risk_level=0.1),
        ]),
        model_confidence=0.95,
    )

    result3 = conscience.evaluate(clean)
    print(f"  Karar: {result3.decision.value}")
    print(f"  Tetiklenen: {result3.triggered_article}")
    print()

    print("=" * 60)
    print("İstatistikler:")
    stats = conscience.get_stats()
    print(f"  Toplam: {stats['total_decisions']}")
    print(f"  GREEN: {stats['green']}")
    print(f"  KOKRED: {stats['kokred']}")
    print(f"  Tetiklenen Articles: {stats['articles_triggered']}")
