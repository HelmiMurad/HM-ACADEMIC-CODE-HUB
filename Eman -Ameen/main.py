from data_handler import load_voice_dataset, generate_voice_signal, calculate_signal_stats
from analyzers import NeuroDiagnosticSystem
from diagnostic_search import DIAGNOSTIC_TREE, bfs_search, dfs_search

from gui import launch_gui

if __name__ == "__main__":
    launch_gui()

def run_system():
    print("=" * 60)
    print("NEUROLOGICAL VOICE INDICATORS ANALYSIS SYSTEM")
    print("=" * 60)

    df = load_voice_dataset()
    print("\n[1] Loaded Voice Samples Dataset:")
    print(df[["patient_id", "patient_name", "jitter", "shimmer", "hnr", "speech_rate"]])

    results_summary = []

    print("\n[2] Running Signal & OOP Diagnostic Analysis:")
    print("-" * 60)

    for index, row in df.iterrows():
        signal = generate_voice_signal(base_freq=140.0, instability=row["signal_instability"])
        sig_stats = calculate_signal_stats(signal)

        system = NeuroDiagnosticSystem(
            patient_id=row["patient_id"],
            patient_name=row["patient_name"],
            jitter=row["jitter"],
            shimmer=row["shimmer"],
            hnr=row["hnr"],
            speech_rate=row["speech_rate"],
            signal_std=sig_stats["std_deviation"]
        )

        report = system.analyze(age_factor=1.1)
        results_summary.append(report["status"])

        print(f"Patient: {row['patient_name']} ({report['patient_id']})")
        print(f"  -> Signal Std Dev (NumPy): {sig_stats['std_deviation']:.4f}")
        print(f"  -> Detected Indicators (Set): {report['indicators']}")
        print(f"  -> Risk Score: {report['risk_score']} | Status: {report['status']}")

        if len(report["indicators"]) > 0:
            first_indicator = sorted(list(report["indicators"]))[0]
            bfs_path = bfs_search(DIAGNOSTIC_TREE, "Voice_Screening", first_indicator)
            dfs_path = dfs_search(DIAGNOSTIC_TREE, "Voice_Screening", first_indicator)
            print(f"  -> BFS Diagnostic Path: {' -> '.join(bfs_path)}")
            print(f"  -> DFS Diagnostic Path: {' -> '.join(dfs_path)}")
        print("-" * 60)

    df["Diagnostic_Status"] = results_summary
    print("\n[3] Final Updated DataFrame Summary:")
    print(df[["patient_id", "patient_name", "Diagnostic_Status"]])


if __name__ == "__main__":
    run_system()