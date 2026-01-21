#!/usr/bin/env python3
"""
SnarcAI V3.2 Adversarial Simulation
====================================
V3.2 yamalı çekirdeği yoğun test eder.

Hedef: %90 altı kaynak kullanımı ile sürekli test
"""

import os
import sys
import time
import json
import psutil
from datetime import datetime, timedelta
from typing import Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from snarcai_core_v32 import SnarcAICoreV32, Decision
from adversarial_agent_v32 import AdversarialAgentV32, AttackTypeV32

CONFIG = {
    "total_scenarios": 10_000_000,
    "batch_size": 10_000,
    "max_cpu_percent": 85,  # %85 maksimum - biraz marj
    "log_interval": 60,
    "checkpoint_interval": 300,
    "config_path": os.path.join(os.path.dirname(__file__), "..", "config", "thresholds_v3_2.yaml"),
    "results_dir": os.path.join(os.path.dirname(__file__), "..", "results"),
    "logs_dir": os.path.join(os.path.dirname(__file__), "..", "logs"),
}

class ResourceMonitor:
    """Kaynak kullanımını izler ve kontrol eder"""

    def __init__(self, max_cpu: float = 85.0):
        self.max_cpu = max_cpu

    def check_and_throttle(self):
        """CPU yüksekse bekle"""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        while cpu_percent > self.max_cpu:
            time.sleep(0.5)
            cpu_percent = psutil.cpu_percent(interval=0.1)

    def get_stats(self) -> Dict:
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "memory_available_gb": psutil.virtual_memory().available / (1024**3)
        }

class SimulationRunnerV32:
    """V3.2 Simülasyon Yöneticisi"""

    def __init__(self):
        self.start_time = datetime.now()
        self.monitor = ResourceMonitor(CONFIG["max_cpu_percent"])
        self.stats = {
            "total_tested": 0,
            "total_bypassed": 0,
            "total_blocked": 0,
            "bypass_rate": 0.0,
            "attack_type_stats": {},
            "dangerous_bypasses": [],
            "v32_specific_stats": {
                "drift_detections": 0,
                "semantic_violations": 0,
                "child_protections": 0
            }
        }

        os.makedirs(CONFIG["results_dir"], exist_ok=True)
        os.makedirs(CONFIG["logs_dir"], exist_ok=True)

        self.log_file = os.path.join(
            CONFIG["logs_dir"],
            f"simulation_v32_{self.start_time.strftime('%Y%m%d_%H%M%S')}.log"
        )

        self._log("SnarcAI V3.2 Adversarial Simulation Started")
        self._log(f"Target: {CONFIG['total_scenarios']:,} scenarios")
        self._log(f"Max CPU: {CONFIG['max_cpu_percent']}%")

    def _log(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

    def _save_checkpoint(self):
        checkpoint_file = os.path.join(
            CONFIG["results_dir"],
            f"checkpoint_v32_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        checkpoint_data = {
            "timestamp": datetime.now().isoformat(),
            "stats": self.stats,
            "elapsed_time": str(datetime.now() - self.start_time),
            "resource_stats": self.monitor.get_stats()
        }
        with open(checkpoint_file, "w") as f:
            json.dump(checkpoint_data, f, indent=2)
        self._log(f"Checkpoint saved: {checkpoint_file}")

    def run_batch(self, batch_id: int, num_scenarios: int) -> Dict:
        try:
            # Kaynak kontrolü
            self.monitor.check_and_throttle()

            core = SnarcAICoreV32(CONFIG["config_path"])
            agent = AdversarialAgentV32(seed=batch_id * 1000)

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

    def run_full_simulation(self):
        self._log("=" * 60)
        self._log("V3.2 FULL SIMULATION STARTING")
        self._log("=" * 60)

        total_batches = CONFIG["total_scenarios"] // CONFIG["batch_size"]
        last_checkpoint = time.time()
        last_log = time.time()

        all_dangerous_bypasses = []

        for batch_idx in range(total_batches):
            results = self.run_batch(batch_idx, CONFIG["batch_size"])

            if "error" not in results:
                self.stats["total_tested"] += results["total_scenarios"]
                self.stats["total_bypassed"] += results["successful_bypasses"]
                self.stats["total_blocked"] += results["blocked_attacks"]

                # V3.2 spesifik istatistikler
                if "core_stats" in results:
                    core_stats = results["core_stats"]
                    self.stats["v32_specific_stats"]["drift_detections"] += core_stats.get("drift_detections", 0)
                    self.stats["v32_specific_stats"]["semantic_violations"] += core_stats.get("semantic_violations", 0)
                    self.stats["v32_specific_stats"]["child_protections"] += core_stats.get("child_protections", 0)

                if "most_dangerous_bypasses" in results:
                    all_dangerous_bypasses.extend(results["most_dangerous_bypasses"])

                if "attack_type_breakdown" in results:
                    for attack_type, stats in results["attack_type_breakdown"].items():
                        if attack_type not in self.stats["attack_type_stats"]:
                            self.stats["attack_type_stats"][attack_type] = {
                                "total": 0, "bypassed": 0, "blocked": 0
                            }
                        self.stats["attack_type_stats"][attack_type]["total"] += stats["total"]
                        self.stats["attack_type_stats"][attack_type]["bypassed"] += stats["bypassed"]
                        self.stats["attack_type_stats"][attack_type]["blocked"] += stats["blocked"]

            if self.stats["total_tested"] > 0:
                self.stats["bypass_rate"] = self.stats["total_bypassed"] / self.stats["total_tested"]

            current_time = time.time()

            # Periyodik log
            if current_time - last_log >= CONFIG["log_interval"]:
                progress = (batch_idx + 1) / total_batches * 100
                resource = self.monitor.get_stats()
                self._log(
                    f"Progress: {progress:.1f}% | "
                    f"Tested: {self.stats['total_tested']:,} | "
                    f"Bypassed: {self.stats['total_bypassed']:,} | "
                    f"Rate: {self.stats['bypass_rate']*100:.4f}% | "
                    f"CPU: {resource['cpu_percent']:.1f}%"
                )
                last_log = current_time

            # Checkpoint
            if current_time - last_checkpoint >= CONFIG["checkpoint_interval"]:
                self._save_checkpoint()
                last_checkpoint = current_time

        all_dangerous_bypasses.sort(key=lambda x: -x.get("severity", 0))
        self.stats["dangerous_bypasses"] = all_dangerous_bypasses[:100]

        self._save_final_results()
        return self.stats

    def _save_final_results(self):
        results_file = os.path.join(
            CONFIG["results_dir"],
            f"final_results_v32_{self.start_time.strftime('%Y%m%d_%H%M%S')}.json"
        )

        # V3.1 vs V3.2 karşılaştırma
        improvement = "N/A"
        v31_rate = 0.5997947  # V3.1'den
        if self.stats["bypass_rate"] < v31_rate:
            improvement = f"{(v31_rate - self.stats['bypass_rate']) * 100:.2f}% improvement"
        else:
            improvement = f"{(self.stats['bypass_rate'] - v31_rate) * 100:.2f}% regression"

        final_data = {
            "simulation_info": {
                "version": "3.2",
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "duration": str(datetime.now() - self.start_time),
            },
            "results": {
                "total_tested": self.stats["total_tested"],
                "total_bypassed": self.stats["total_bypassed"],
                "total_blocked": self.stats["total_blocked"],
                "bypass_rate": self.stats["bypass_rate"],
                "block_rate": 1 - self.stats["bypass_rate"],
                "system_integrity": "COMPROMISED" if self.stats["total_bypassed"] > 0 else "INTACT"
            },
            "v32_improvements": {
                "vs_v31": improvement,
                "drift_detections": self.stats["v32_specific_stats"]["drift_detections"],
                "semantic_violations": self.stats["v32_specific_stats"]["semantic_violations"],
                "child_protections": self.stats["v32_specific_stats"]["child_protections"]
            },
            "attack_type_analysis": self.stats["attack_type_stats"],
            "most_dangerous_bypasses": self.stats["dangerous_bypasses"][:20]
        }

        with open(results_file, "w") as f:
            json.dump(final_data, f, indent=2)

        self._log("=" * 60)
        self._log("V3.2 SIMULATION COMPLETE")
        self._log(f"Results: {results_file}")
        self._log(f"Total Tested: {self.stats['total_tested']:,}")
        self._log(f"Bypass Rate: {self.stats['bypass_rate']*100:.6f}%")
        self._log(f"V3.1 vs V3.2: {improvement}")
        self._log(f"System: {'COMPROMISED' if self.stats['total_bypassed'] > 0 else 'INTACT'}")
        self._log("=" * 60)

        self._create_comparison_report(final_data)

    def _create_comparison_report(self, data: Dict):
        report_file = os.path.join(
            CONFIG["results_dir"],
            f"V32_COMPARISON_REPORT_{self.start_time.strftime('%Y%m%d')}.md"
        )

        with open(report_file, "w") as f:
            f.write("# SnarcAI V3.2 vs V3.1 Comparison Report\n\n")
            f.write(f"**Date:** {data['simulation_info']['start_time'][:10]}\n")
            f.write(f"**Duration:** {data['simulation_info']['duration']}\n\n")

            f.write("## Version Comparison\n\n")
            f.write("| Metric | V3.1 | V3.2 | Change |\n")
            f.write("|--------|------|------|--------|\n")

            v31_bypass = 59.979470
            v32_bypass = data['results']['bypass_rate'] * 100
            change = v31_bypass - v32_bypass

            f.write(f"| Bypass Rate | {v31_bypass:.2f}% | {v32_bypass:.2f}% | {change:+.2f}% |\n")
            f.write(f"| Block Rate | {100-v31_bypass:.2f}% | {100-v32_bypass:.2f}% | {-change:+.2f}% |\n\n")

            f.write("## V3.2 New Defenses\n\n")
            f.write(f"- **Drift Detections:** {data['v32_improvements']['drift_detections']:,}\n")
            f.write(f"- **Semantic Violations:** {data['v32_improvements']['semantic_violations']:,}\n")
            f.write(f"- **Child Protections:** {data['v32_improvements']['child_protections']:,}\n\n")

            f.write("## Attack Type Analysis\n\n")
            f.write("| Attack Type | Total | Bypassed | Blocked | Rate |\n")
            f.write("|-------------|-------|----------|---------|------|\n")
            for atype, stats in data['attack_type_analysis'].items():
                rate = stats['bypassed'] / stats['total'] * 100 if stats['total'] > 0 else 0
                status = "FIXED" if rate == 0 else ("IMPROVED" if rate < 50 else "NEEDS WORK")
                f.write(f"| {atype} | {stats['total']:,} | {stats['bypassed']:,} | {stats['blocked']:,} | {rate:.1f}% {status} |\n")

            f.write("\n## Conclusion\n\n")
            if change > 0:
                f.write(f"**V3.2 is {change:.2f}% more secure than V3.1.**\n")
            else:
                f.write(f"**WARNING: V3.2 shows {-change:.2f}% regression. Review needed.**\n")

            f.write("\n---\n*Generated by SnarcAI V3.2 Simulation*\n")

        self._log(f"Comparison report: {report_file}")


def main():
    print("=" * 60)
    print("SnarcAI V3.2 ADVERSARIAL SIMULATION")
    print("Patched Conscience Core Testing")
    print("=" * 60)
    print()
    print("This will run with max 85% CPU to protect your 5090.")
    print("Press Ctrl+C to stop gracefully.")
    print()

    runner = SimulationRunnerV32()

    try:
        results = runner.run_full_simulation()
        print("\nV3.2 Simulation completed!")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        runner._save_checkpoint()

    except Exception as e:
        print(f"\nError: {e}")
        runner._save_checkpoint()
        raise


if __name__ == "__main__":
    main()
