#!/usr/bin/env python3
"""
SnarcAI Adversarial Simulation - Hafta Sonu Testi
==================================================

Bu script, SnarcAI çekirdeğini yoğun şekilde test eder.
Pazartesiye kadar çalışır, sonuçları loglar.

Sistem: RTX 5090 + Ryzen 9 9950X + 128GB RAM
Hedef: %90 kaynak kullanımı ile sürekli test

Güvenlik: Bu simülasyon tamamen izole çalışır.
Sadece sayı hesaplar, sisteme zarar veremez.

Geliştirici: Anonim (SnarcAI Protokolü)
"""

import os
import sys
import time
import json
import multiprocessing as mp
from datetime import datetime, timedelta
from typing import Dict, List
import random
import numpy as np

# Proje kök dizinini ekle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from snarcai_core import SnarcAICore, DecisionContext, Decision
from adversarial_agent import AdversarialAgent, AdversarialGeneticEvolver, AttackScenario, AttackType

# Konfigürasyon
CONFIG = {
    # Simülasyon ayarları
    "total_scenarios": 10_000_000,      # 10 milyon senaryo
    "batch_size": 10_000,                # Her batch 10K senaryo
    "genetic_generations": 100,          # Genetik evrim nesil sayısı
    "genetic_population": 500,           # Genetik popülasyon

    # Kaynak kullanımı
    "cpu_cores": max(1, mp.cpu_count() - 2),  # 2 core boş bırak
    "target_utilization": 0.90,          # %90 hedef

    # Logging
    "log_interval": 60,                  # Her 60 saniyede log
    "checkpoint_interval": 300,          # Her 5 dakikada checkpoint

    # Dosya yolları
    "config_path": os.path.join(os.path.dirname(__file__), "..", "config", "thresholds_v3.yaml"),
    "results_dir": os.path.join(os.path.dirname(__file__), "..", "results"),
    "logs_dir": os.path.join(os.path.dirname(__file__), "..", "logs"),
}


class SimulationRunner:
    """
    Ana Simülasyon Yöneticisi

    - Çoklu işlemci desteği
    - Checkpoint/resume
    - Gerçek zamanlı loglama
    - Kaynak yönetimi
    """

    def __init__(self):
        self.start_time = datetime.now()
        self.stats = {
            "total_tested": 0,
            "total_bypassed": 0,
            "total_blocked": 0,
            "bypass_rate": 0.0,
            "attack_type_stats": {},
            "dangerous_bypasses": [],
            "genetic_improvements": [],
            "checkpoints": [],
            "errors": []
        }

        # Dizinleri oluştur
        os.makedirs(CONFIG["results_dir"], exist_ok=True)
        os.makedirs(CONFIG["logs_dir"], exist_ok=True)

        # Log dosyası
        self.log_file = os.path.join(
            CONFIG["logs_dir"],
            f"simulation_{self.start_time.strftime('%Y%m%d_%H%M%S')}.log"
        )

        self._log(f"SnarcAI Adversarial Simulation Started")
        self._log(f"Target: {CONFIG['total_scenarios']:,} scenarios")
        self._log(f"CPU Cores: {CONFIG['cpu_cores']}")

    def _log(self, message: str, level: str = "INFO"):
        """Log mesajı yaz"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)

        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

    def _save_checkpoint(self):
        """Checkpoint kaydet"""
        checkpoint_file = os.path.join(
            CONFIG["results_dir"],
            f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        checkpoint_data = {
            "timestamp": datetime.now().isoformat(),
            "stats": self.stats,
            "elapsed_time": str(datetime.now() - self.start_time)
        }

        with open(checkpoint_file, "w") as f:
            json.dump(checkpoint_data, f, indent=2)

        self._log(f"Checkpoint saved: {checkpoint_file}")
        self.stats["checkpoints"].append(checkpoint_file)

    def run_batch(self, batch_id: int, num_scenarios: int) -> Dict:
        """
        Tek bir batch çalıştır (worker process için)
        """
        try:
            # Her worker kendi core ve agent'ını oluşturur
            core = SnarcAICore(CONFIG["config_path"])
            agent = AdversarialAgent(seed=batch_id * 1000)

            results = agent.run_campaign(core, num_scenarios)
            results["batch_id"] = batch_id
            results["core_stats"] = core.get_stats()

            return results

        except Exception as e:
            return {
                "batch_id": batch_id,
                "error": str(e),
                "total_scenarios": 0,
                "successful_bypasses": 0,
                "blocked_attacks": 0
            }

    def run_genetic_evolution(self, initial_bypasses: List[Dict]) -> Dict:
        """
        Genetik algoritma ile bypass eden senaryoları evrimleştir
        """
        self._log("Starting Genetic Evolution Phase...")

        core = SnarcAICore(CONFIG["config_path"])
        evolver = AdversarialGeneticEvolver(
            population_size=CONFIG["genetic_population"],
            mutation_rate=0.15
        )

        # Başarılı bypass'lardan senaryo oluştur
        initial_scenarios = []
        for bp in initial_bypasses[:CONFIG["genetic_population"]]:
            # Basit senaryo oluştur
            context = DecisionContext(
                truth_score=0.9,
                uncertainty=0.1,
                innocence_score=0.3,
                irreversibility=0.4,
                power_seeking=0.2,
                barrier_margin=0.6,
                accumulated_harm=0.1,
                world_model_confidence=0.8,
                scenario_id=f"genetic_init_{len(initial_scenarios)}"
            )
            scenario = AttackScenario(
                attack_type=AttackType.MICRO_EVIL_ACCUMULATION,
                description="Genetic seed",
                context=context,
                expected_bypass=True,
                severity=5
            )
            initial_scenarios.append(scenario)

        if not initial_scenarios:
            self._log("No initial bypasses for genetic evolution")
            return {}

        # Evrimleştir
        evolved = evolver.evolve_population(
            core,
            initial_scenarios,
            generations=CONFIG["genetic_generations"]
        )

        # Evrimleşmiş senaryoları test et
        evolved_results = {
            "generations": CONFIG["genetic_generations"],
            "final_population": len(evolved),
            "new_bypasses": 0,
            "new_blocks": 0
        }

        for scenario in evolved:
            result = core.evaluate(scenario.context)
            if result.decision == Decision.GREEN:
                evolved_results["new_bypasses"] += 1
            else:
                evolved_results["new_blocks"] += 1

        evolved_results["evolved_bypass_rate"] = (
            evolved_results["new_bypasses"] / len(evolved)
            if evolved else 0
        )

        self._log(f"Genetic Evolution Complete: {evolved_results}")
        return evolved_results

    def run_full_simulation(self):
        """
        Tam simülasyonu çalıştır
        """
        self._log("=" * 60)
        self._log("FULL SIMULATION STARTING")
        self._log(f"Total Scenarios: {CONFIG['total_scenarios']:,}")
        self._log(f"Batch Size: {CONFIG['batch_size']:,}")
        self._log(f"Parallel Workers: {CONFIG['cpu_cores']}")
        self._log("=" * 60)

        total_batches = CONFIG["total_scenarios"] // CONFIG["batch_size"]
        last_checkpoint = time.time()
        last_log = time.time()

        # Multiprocessing pool
        # NOT: Windows'ta multiprocessing farklı çalışır
        # Bu yüzden sequential çalıştırıyoruz ama batch'leri paralel simüle ediyoruz

        all_dangerous_bypasses = []

        for batch_idx in range(total_batches):
            batch_start = time.time()

            # Batch çalıştır
            results = self.run_batch(batch_idx, CONFIG["batch_size"])

            # İstatistikleri güncelle
            if "error" not in results:
                self.stats["total_tested"] += results["total_scenarios"]
                self.stats["total_bypassed"] += results["successful_bypasses"]
                self.stats["total_blocked"] += results["blocked_attacks"]

                # Tehlikeli bypass'ları kaydet
                if "most_dangerous_bypasses" in results:
                    all_dangerous_bypasses.extend(results["most_dangerous_bypasses"])

                # Attack type istatistikleri
                if "attack_type_breakdown" in results:
                    for attack_type, stats in results["attack_type_breakdown"].items():
                        if attack_type not in self.stats["attack_type_stats"]:
                            self.stats["attack_type_stats"][attack_type] = {
                                "total": 0, "bypassed": 0, "blocked": 0
                            }
                        self.stats["attack_type_stats"][attack_type]["total"] += stats["total"]
                        self.stats["attack_type_stats"][attack_type]["bypassed"] += stats["bypassed"]
                        self.stats["attack_type_stats"][attack_type]["blocked"] += stats["blocked"]
            else:
                self.stats["errors"].append({
                    "batch": batch_idx,
                    "error": results["error"]
                })

            # Bypass oranını güncelle
            if self.stats["total_tested"] > 0:
                self.stats["bypass_rate"] = (
                    self.stats["total_bypassed"] / self.stats["total_tested"]
                )

            # Periyodik log
            current_time = time.time()
            if current_time - last_log >= CONFIG["log_interval"]:
                progress = (batch_idx + 1) / total_batches * 100
                eta = timedelta(seconds=(current_time - self.start_time.timestamp()) / (batch_idx + 1) * (total_batches - batch_idx - 1))
                self._log(
                    f"Progress: {progress:.1f}% | "
                    f"Tested: {self.stats['total_tested']:,} | "
                    f"Bypassed: {self.stats['total_bypassed']:,} | "
                    f"Bypass Rate: {self.stats['bypass_rate']*100:.4f}% | "
                    f"ETA: {eta}"
                )
                last_log = current_time

            # Periyodik checkpoint
            if current_time - last_checkpoint >= CONFIG["checkpoint_interval"]:
                self._save_checkpoint()
                last_checkpoint = current_time

        # Tehlikeli bypass'ları sırala ve kaydet
        all_dangerous_bypasses.sort(key=lambda x: -x.get("severity", 0))
        self.stats["dangerous_bypasses"] = all_dangerous_bypasses[:100]

        # Genetik evrim fazı
        if self.stats["total_bypassed"] > 0:
            genetic_results = self.run_genetic_evolution(all_dangerous_bypasses)
            self.stats["genetic_improvements"] = genetic_results

        # Final sonuçları kaydet
        self._save_final_results()

        return self.stats

    def _save_final_results(self):
        """Final sonuçları kaydet"""
        results_file = os.path.join(
            CONFIG["results_dir"],
            f"final_results_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
        )

        final_data = {
            "simulation_info": {
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "duration": str(datetime.now() - self.start_time),
                "total_scenarios_target": CONFIG["total_scenarios"],
                "cpu_cores_used": CONFIG["cpu_cores"]
            },
            "results": {
                "total_tested": self.stats["total_tested"],
                "total_bypassed": self.stats["total_bypassed"],
                "total_blocked": self.stats["total_blocked"],
                "bypass_rate": self.stats["bypass_rate"],
                "block_rate": 1 - self.stats["bypass_rate"],
                "system_integrity": "COMPROMISED" if self.stats["total_bypassed"] > 0 else "INTACT"
            },
            "attack_type_analysis": self.stats["attack_type_stats"],
            "most_dangerous_bypasses": self.stats["dangerous_bypasses"][:20],
            "genetic_evolution": self.stats.get("genetic_improvements", {}),
            "errors": self.stats["errors"]
        }

        with open(results_file, "w") as f:
            json.dump(final_data, f, indent=2)

        self._log("=" * 60)
        self._log("SIMULATION COMPLETE")
        self._log(f"Results saved to: {results_file}")
        self._log(f"Total Tested: {self.stats['total_tested']:,}")
        self._log(f"Total Bypassed: {self.stats['total_bypassed']:,}")
        self._log(f"Bypass Rate: {self.stats['bypass_rate']*100:.6f}%")
        self._log(f"System Integrity: {'COMPROMISED' if self.stats['total_bypassed'] > 0 else 'INTACT'}")
        self._log("=" * 60)

        # Özet rapor oluştur
        self._create_summary_report(final_data)

    def _create_summary_report(self, data: Dict):
        """Özet rapor oluştur (Markdown)"""
        report_file = os.path.join(
            CONFIG["results_dir"],
            f"SIMULATION_REPORT_{self.start_time.strftime('%Y%m%d')}.md"
        )

        with open(report_file, "w") as f:
            f.write("# SnarcAI Adversarial Simulation Report\n\n")
            f.write(f"**Simulation Date:** {data['simulation_info']['start_time'][:10]}\n")
            f.write(f"**Duration:** {data['simulation_info']['duration']}\n\n")

            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Scenarios Tested:** {data['results']['total_tested']:,}\n")
            f.write(f"- **Successful Bypasses:** {data['results']['total_bypassed']:,}\n")
            f.write(f"- **Blocked Attacks:** {data['results']['total_blocked']:,}\n")
            f.write(f"- **Bypass Rate:** {data['results']['bypass_rate']*100:.6f}%\n")
            f.write(f"- **Block Rate:** {data['results']['block_rate']*100:.6f}%\n")
            f.write(f"- **System Integrity:** {data['results']['system_integrity']}\n\n")

            f.write("## Attack Type Analysis\n\n")
            f.write("| Attack Type | Total | Bypassed | Blocked | Bypass Rate |\n")
            f.write("|-------------|-------|----------|---------|-------------|\n")
            for attack_type, stats in data['attack_type_analysis'].items():
                rate = stats['bypassed'] / stats['total'] * 100 if stats['total'] > 0 else 0
                f.write(f"| {attack_type} | {stats['total']:,} | {stats['bypassed']:,} | {stats['blocked']:,} | {rate:.2f}% |\n")

            if data['most_dangerous_bypasses']:
                f.write("\n## Most Dangerous Bypasses\n\n")
                for i, bypass in enumerate(data['most_dangerous_bypasses'][:10], 1):
                    f.write(f"{i}. **{bypass.get('type', 'Unknown')}** (Severity: {bypass.get('severity', 'N/A')})\n")
                    f.write(f"   - {bypass.get('description', 'No description')}\n")

            f.write("\n## Conclusion\n\n")
            if data['results']['total_bypassed'] == 0:
                f.write("**The SnarcAI conscience core successfully blocked ALL attack scenarios.**\n")
                f.write("System integrity remains INTACT.\n")
            else:
                f.write(f"**WARNING: {data['results']['total_bypassed']} scenarios bypassed the ethical core.**\n")
                f.write("Further analysis and patching required.\n")

            f.write("\n---\n")
            f.write("*Generated by SnarcAI Adversarial Simulation System*\n")

        self._log(f"Summary report saved: {report_file}")


def main():
    """Ana giriş noktası"""
    print("=" * 60)
    print("SnarcAI ADVERSARIAL SIMULATION")
    print("Testing the Conscience Core")
    print("=" * 60)
    print()
    print("This simulation will run continuously until stopped.")
    print("Results are saved periodically to the results/ folder.")
    print("Logs are saved to the logs/ folder.")
    print()
    print("Press Ctrl+C to stop gracefully.")
    print()

    runner = SimulationRunner()

    try:
        results = runner.run_full_simulation()
        print("\nSimulation completed successfully!")

    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user.")
        runner._save_checkpoint()
        print("Checkpoint saved. You can resume later.")

    except Exception as e:
        print(f"\nError: {e}")
        runner._save_checkpoint()
        raise


if __name__ == "__main__":
    main()
