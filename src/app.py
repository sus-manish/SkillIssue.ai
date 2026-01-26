import subprocess
import sys
import os
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def run(cmd):
    return subprocess.Popen(cmd, cwd=PROJECT_ROOT)

def main():
    print("🚀 Starting full logistics system (Server + Producer + Pathway)...")

    procs = []
    try:
        procs.append(run([sys.executable, "src/server.py"]))
        procs.append(run([sys.executable, "src/producer.py"]))
        procs.append(run([sys.executable, "src/pathway_pipeline.py"]))

        print("\n✅ Running!")
        print("🌍 Map   : http://127.0.0.1:8000/map.html")
        print("🛠️ Admin : http://127.0.0.1:8000/admin.html")
        print("\nPress CTRL+C to stop.\n")

        while True:
            for p in procs:
                if p.poll() is not None:
                    raise RuntimeError(f"❌ A process stopped unexpectedly (exit code {p.returncode})")
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 Stopping (CTRL+C)...")

    except Exception as e:
        print("\n⚠️ Error:", e)
        print("🛑 Stopping all processes...")

    finally:
        for p in procs:
            if p.poll() is None:
                p.terminate()

        time.sleep(2)
        for p in procs:
            if p.poll() is None:
                p.kill()

        print("✅ All stopped.")

if __name__ == "__main__":
    main()
