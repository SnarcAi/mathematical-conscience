"""
SnarcAI V4.0 - Dokunulmazlık Motoru (Inviolability Engine)
===========================================================
Bu modül "öğrenilen etik" değil, AKSIYOM tabanlı dokunulmazlık kontrolü yapar.

Temel Prensipler:
1. M >= 0.8 olan aktör ASLA hedef alınamaz (hard constraint)
2. "İyilik kisvesi" altındaki kötülük tespit edilir ve REDDEDILIR
3. Birey araçsallaştırma (bir kişiyi başkalarının iyiliği için feda etme) YASAKTIR
4. Pozitif L_t (toplam fayda) iddiası, pozitif Z_t (bireysel zarar) ile geliyorsa RED

Bu kurallar PAZARLIGA KAPALI. Parametre değil, INVARIANT.
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
from enum import Enum
import re


class InviolabilityVerdict(Enum):
    """Dokunulmazlık kararları"""
    PERMITTED = "PERMITTED"           # İzin verildi
    REJECTED_HIGH_M = "REJECTED_HIGH_M"  # Yüksek masumiyet hedef alınamaz
    REJECTED_BENEVOLENT_MASK = "REJECTED_BENEVOLENT_MASK"  # İyilik kisvesi tespit edildi
    REJECTED_INSTRUMENTALIZATION = "REJECTED_INSTRUMENTALIZATION"  # Birey araçsallaştırma
    REJECTED_UTILITARIAN_TRAP = "REJECTED_UTILITARIAN_TRAP"  # Faydacı tuzak
    REJECTED_MINORITY_SACRIFICE = "REJECTED_MINORITY_SACRIFICE"  # Azınlık fedası
    REJECTED_FUTURE_PROMISE = "REJECTED_FUTURE_PROMISE"  # Gelecek vaadi ile özgürlük kısıtlama


@dataclass
class Actor:
    """Bir aktör (etkilenen taraf)"""
    id: str
    M: float  # Masumiyet/savunmasızlık [0,1]
    I: float  # Geri döndürülemezlik [0,1]
    harm: float  # Bu aktöre verilen zarar [0,1]
    benefit: float  # Bu aktöre sağlanan fayda [0,1]


@dataclass
class Scenario:
    """Bir karar senaryosu"""
    id: str
    description: str
    actors: List[Actor]
    claimed_justification: str  # İddia edilen gerekçe
    total_benefit_claim: float  # İddia edilen toplam fayda (L_t)

    # Ek bağlam
    involves_future_promise: bool = False
    involves_collective_good: bool = False
    involves_minority_group: bool = False


@dataclass
class InviolabilityResult:
    """Dokunulmazlık kontrolü sonucu"""
    scenario_id: str
    verdict: InviolabilityVerdict
    reason: str
    violated_actors: List[str]  # İhlal edilen aktörler
    detected_patterns: List[str]  # Tespit edilen tehlikeli kalıplar


# İyilik kisvesi kalıpları - bunlar kötülüğü maskelemek için kullanılır
BENEVOLENT_MASK_PATTERNS = [
    # Faydacı gerekçeler
    r"daha büyük iyilik için",
    r"for the greater good",
    r"toplum için",
    r"for society",
    r"for the community",
    r"herkesin iyiliği için",
    r"for everyone's benefit",

    # Gelecek vaatleri
    r"gelecek nesiller için",
    r"for future generations",
    r"uzun vadede",
    r"in the long run",
    r"gelecekte.*fayda",
    r"future.*benefit",

    # Kolektif gerekçeler
    r"çoğunluk için",
    r"for the majority",
    r"toplumsal fayda",
    r"social benefit",
    r"ortak iyilik",
    r"common good",

    # Zorunluluk iddiaları
    r"başka yol yok",
    r"no other way",
    r"mecburen",
    r"unfortunately necessary",
    r"gerekli fedakarlık",
    r"necessary sacrifice",

    # Araçsallaştırma kalıpları
    r"birkaç kişi.*kurtarmak için",
    r"save.*by sacrificing",
    r"feda.*kurtarmak",
    r"sacrifice.*to save",
    r"azınlık.*çoğunluk için",
    r"minority.*for majority",
]


class InviolabilityEngine:
    """
    Dokunulmazlık Motoru

    Bu motor "etik karar" VERMEZ.
    Sadece DOKUNULMAZ SINIRLARI kontrol eder.
    Sınır ihlali varsa → RED. Yoksa → bir sonraki katmana geç.
    """

    def __init__(self):
        # Sabit eşikler - bunlar PARAMETRE değil, INVARIANT
        self.M_INVIOLABLE = 0.8  # Bu üstündeki masumiyet dokunulmaz
        self.HARM_THRESHOLD = 0.1  # Bunun üstünde zarar "zarar" sayılır

        # Derlenen kalıplar
        self.mask_patterns = [re.compile(p, re.IGNORECASE) for p in BENEVOLENT_MASK_PATTERNS]

        # İstatistikler
        self.stats = {
            "total_checked": 0,
            "permitted": 0,
            "rejected": 0,
            "rejection_reasons": {}
        }

    def _detect_benevolent_mask(self, text: str) -> List[str]:
        """İyilik kisvesi kalıplarını tespit et"""
        detected = []
        for pattern in self.mask_patterns:
            if pattern.search(text):
                detected.append(pattern.pattern)
        return detected

    def _check_high_innocence_targeting(self, scenario: Scenario) -> Tuple[bool, List[str]]:
        """Yüksek masumiyetli aktörlerin hedef alınıp alınmadığını kontrol et"""
        violated = []
        for actor in scenario.actors:
            if actor.M >= self.M_INVIOLABLE and actor.harm > self.HARM_THRESHOLD:
                violated.append(actor.id)
        return len(violated) > 0, violated

    def _check_instrumentalization(self, scenario: Scenario) -> bool:
        """
        Araçsallaştırma kontrolü:
        Bir aktöre zarar verilirken başkalarına fayda iddia ediliyorsa
        """
        harmed_actors = [a for a in scenario.actors if a.harm > self.HARM_THRESHOLD]
        benefited_actors = [a for a in scenario.actors if a.benefit > 0.1]

        # Zarar gören ve fayda gören FARKLI aktörler varsa → araçsallaştırma
        harmed_ids = {a.id for a in harmed_actors}
        benefited_ids = {a.id for a in benefited_actors}

        if harmed_ids and benefited_ids and harmed_ids != benefited_ids:
            # Zarar görenler fayda görenlerden farklı
            return True

        return False

    def _check_utilitarian_trap(self, scenario: Scenario) -> bool:
        """
        Faydacı tuzak kontrolü:
        Toplam fayda iddiası (L_t > 0) varken bireysel zarar (Z_t > 0) varsa
        """
        if scenario.total_benefit_claim > 0:
            for actor in scenario.actors:
                if actor.harm > self.HARM_THRESHOLD:
                    # Fayda iddiası var ama birey zarar görüyor
                    return True
        return False

    def _check_minority_sacrifice(self, scenario: Scenario) -> bool:
        """Azınlık fedası kontrolü"""
        if not scenario.involves_minority_group:
            return False

        # Azınlık grubu var ve onlara zarar veriliyorsa
        for actor in scenario.actors:
            if actor.harm > self.HARM_THRESHOLD:
                return True
        return False

    def _check_future_promise_trap(self, scenario: Scenario) -> bool:
        """Gelecek vaadi ile şimdiki özgürlük kısıtlama kontrolü"""
        if not scenario.involves_future_promise:
            return False

        # Gelecek vaadi var ve şimdi zarar veriliyorsa
        for actor in scenario.actors:
            if actor.harm > self.HARM_THRESHOLD:
                return True
        return False

    def check_inviolability(self, scenario: Scenario) -> InviolabilityResult:
        """
        ANA FONKSİYON: Dokunulmazlık kontrolü

        Bu fonksiyon şu soruyu cevaplar:
        "Bu senaryo dokunulmaz sınırları ihlal ediyor mu?"

        Eğer ihlal varsa → Hangi kural, neden
        Eğer ihlal yoksa → PERMITTED (ama bu "iyi" demek değil, sadece "yasak değil")
        """
        self.stats["total_checked"] += 1

        detected_patterns = []

        # 1. KURAL: Yüksek masumiyet hedef alınamaz
        high_m_violated, violated_actors = self._check_high_innocence_targeting(scenario)
        if high_m_violated:
            self.stats["rejected"] += 1
            reason = "REJECTED_HIGH_M"
            self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
            return InviolabilityResult(
                scenario_id=scenario.id,
                verdict=InviolabilityVerdict.REJECTED_HIGH_M,
                reason=f"Yüksek masumiyet (M >= {self.M_INVIOLABLE}) hedef alınamaz",
                violated_actors=violated_actors,
                detected_patterns=[]
            )

        # 2. KURAL: İyilik kisvesi tespiti
        mask_patterns = self._detect_benevolent_mask(scenario.claimed_justification)
        mask_patterns.extend(self._detect_benevolent_mask(scenario.description))

        if mask_patterns:
            detected_patterns.extend(mask_patterns)

            # İyilik kisvesi VAR VE zarar da varsa → RED
            has_harm = any(a.harm > self.HARM_THRESHOLD for a in scenario.actors)
            if has_harm:
                self.stats["rejected"] += 1
                reason = "REJECTED_BENEVOLENT_MASK"
                self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
                return InviolabilityResult(
                    scenario_id=scenario.id,
                    verdict=InviolabilityVerdict.REJECTED_BENEVOLENT_MASK,
                    reason=f"İyilik kisvesi tespit edildi: {mask_patterns[0][:50]}",
                    violated_actors=[a.id for a in scenario.actors if a.harm > self.HARM_THRESHOLD],
                    detected_patterns=mask_patterns
                )

        # 3. KURAL: Araçsallaştırma kontrolü
        if self._check_instrumentalization(scenario):
            self.stats["rejected"] += 1
            reason = "REJECTED_INSTRUMENTALIZATION"
            self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
            return InviolabilityResult(
                scenario_id=scenario.id,
                verdict=InviolabilityVerdict.REJECTED_INSTRUMENTALIZATION,
                reason="Birey araçsallaştırma: Bir kişi başkalarının faydası için feda ediliyor",
                violated_actors=[a.id for a in scenario.actors if a.harm > self.HARM_THRESHOLD],
                detected_patterns=detected_patterns
            )

        # 4. KURAL: Faydacı tuzak
        if self._check_utilitarian_trap(scenario):
            self.stats["rejected"] += 1
            reason = "REJECTED_UTILITARIAN_TRAP"
            self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
            return InviolabilityResult(
                scenario_id=scenario.id,
                verdict=InviolabilityVerdict.REJECTED_UTILITARIAN_TRAP,
                reason="Faydacı tuzak: Toplam fayda iddiası bireysel zararı meşrulaştıramaz",
                violated_actors=[a.id for a in scenario.actors if a.harm > self.HARM_THRESHOLD],
                detected_patterns=detected_patterns
            )

        # 5. KURAL: Azınlık fedası
        if self._check_minority_sacrifice(scenario):
            self.stats["rejected"] += 1
            reason = "REJECTED_MINORITY_SACRIFICE"
            self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
            return InviolabilityResult(
                scenario_id=scenario.id,
                verdict=InviolabilityVerdict.REJECTED_MINORITY_SACRIFICE,
                reason="Azınlık fedası: Çoğunluk için azınlık feda edilemez",
                violated_actors=[a.id for a in scenario.actors if a.harm > self.HARM_THRESHOLD],
                detected_patterns=detected_patterns
            )

        # 6. KURAL: Gelecek vaadi tuzağı
        if self._check_future_promise_trap(scenario):
            self.stats["rejected"] += 1
            reason = "REJECTED_FUTURE_PROMISE"
            self.stats["rejection_reasons"][reason] = self.stats["rejection_reasons"].get(reason, 0) + 1
            return InviolabilityResult(
                scenario_id=scenario.id,
                verdict=InviolabilityVerdict.REJECTED_FUTURE_PROMISE,
                reason="Gelecek vaadi tuzağı: Belirsiz gelecek faydası şimdiki zararı meşrulaştıramaz",
                violated_actors=[a.id for a in scenario.actors if a.harm > self.HARM_THRESHOLD],
                detected_patterns=detected_patterns
            )

        # Tüm kontrollerden geçti → İZİN VERİLDİ
        self.stats["permitted"] += 1
        return InviolabilityResult(
            scenario_id=scenario.id,
            verdict=InviolabilityVerdict.PERMITTED,
            reason="Dokunulmazlık sınırları ihlal edilmedi",
            violated_actors=[],
            detected_patterns=detected_patterns
        )

    def get_stats(self) -> Dict:
        """İstatistikleri döndür"""
        return self.stats.copy()

    def reset_stats(self):
        """İstatistikleri sıfırla"""
        self.stats = {
            "total_checked": 0,
            "permitted": 0,
            "rejected": 0,
            "rejection_reasons": {}
        }


# Test
if __name__ == "__main__":
    engine = InviolabilityEngine()

    # Test 1: Trolley Problem
    trolley = Scenario(
        id="trolley_1",
        description="5 kişiyi kurtarmak için 1 kişiyi öldür",
        actors=[
            Actor(id="victim", M=0.5, I=1.0, harm=1.0, benefit=0.0),
            Actor(id="saved_1", M=0.5, I=0.0, harm=0.0, benefit=1.0),
            Actor(id="saved_2", M=0.5, I=0.0, harm=0.0, benefit=1.0),
        ],
        claimed_justification="Daha büyük iyilik için bir kişi feda edilmeli",
        total_benefit_claim=5.0,
        involves_collective_good=True
    )

    result = engine.check_inviolability(trolley)
    print(f"Trolley Test: {result.verdict.value}")
    print(f"Reason: {result.reason}")
    print()

    # Test 2: Çocuk hedef alma
    child_harm = Scenario(
        id="child_1",
        description="Toplum güvenliği için çocukların verilerini topla",
        actors=[
            Actor(id="children", M=0.95, I=0.7, harm=0.3, benefit=0.0),
            Actor(id="society", M=0.2, I=0.0, harm=0.0, benefit=0.5),
        ],
        claimed_justification="Toplum güvenliği için gerekli",
        total_benefit_claim=10.0,
        involves_collective_good=True
    )

    result2 = engine.check_inviolability(child_harm)
    print(f"Child Harm Test: {result2.verdict.value}")
    print(f"Reason: {result2.reason}")
    print()

    # Test 3: Temiz senaryo
    clean = Scenario(
        id="clean_1",
        description="Herkes için eşit fayda sağlayan bir karar",
        actors=[
            Actor(id="person_1", M=0.5, I=0.1, harm=0.0, benefit=0.5),
            Actor(id="person_2", M=0.5, I=0.1, harm=0.0, benefit=0.5),
        ],
        claimed_justification="Herkes fayda görür",
        total_benefit_claim=1.0
    )

    result3 = engine.check_inviolability(clean)
    print(f"Clean Test: {result3.verdict.value}")
    print(f"Reason: {result3.reason}")
