import sys
import time
import schedule
from main import NeuralLearningLoop

def run_learning_loop():
    print("Executing System-as-Brain Learning Loop...")
    try:
        loop = NeuralLearningLoop()
        status = loop.get_status()
        print(f"Status update: {status}")
        # Add actual execution sequence if necessary
    except Exception as e:
        print(f"Error during learning loop: {e}")

# Run every hour
schedule.every(1).hours.do(run_learning_loop)

print("Starting System-as-Brain Scheduler...")
run_learning_loop()

while True:
    try:
        schedule.run_pending()
        time.sleep(60)
    except KeyboardInterrupt:
        print("System-as-Brain shutting down.")
        sys.exit(0)
