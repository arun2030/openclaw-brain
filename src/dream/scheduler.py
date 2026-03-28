import sys
import time
import schedule
from synthetic_replay import DreamStateEngine

def run_dream_cycle():
    print("Executing Dream Cycle...")
    try:
        engine = DreamStateEngine()
        engine.run_dream_cycle()
    except Exception as e:
        print(f"Error during dream cycle: {e}")

# Run daily at 3:00 AM as per previous crontab
schedule.every().day.at("03:00").do(run_dream_cycle)

# For testing, we also trigger it once on startup
print("Starting Dream Engine Scheduler...")
run_dream_cycle()

while True:
    try:
        schedule.run_pending()
        time.sleep(60)
    except KeyboardInterrupt:
        print("Dream Engine shutting down.")
        sys.exit(0)
