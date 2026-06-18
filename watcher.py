# watcher.py
# Watches the input folder for new CSV files
# When a new file is detected — automatically runs the classifier
# This is what makes it a TRUE agent — no human trigger needed

import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from main import process_file
from config import INPUT_DIR

class NewFileHandler(FileSystemEventHandler):
    
    def on_created(self, event):
        # Only process CSV files
        if event.is_directory:
            return
        
        filepath = event.src_path
        
        if not filepath.endswith(".csv"):
            return
        
        print(f"\n🚨 NEW FILE DETECTED: {filepath}")
        print("Agent waking up...\n")
        
        # Small delay to make sure file is fully written
        time.sleep(2)
        
        # Run the classifier automatically
        process_file(filepath)

def start_watcher():
    print(f"\n{'='*50}")
    print(f"SKU AGENT — WATCHING FOR NEW FILES")
    print(f"{'='*50}")
    print(f"Watching folder: {INPUT_DIR}")
    print(f"Drop any CSV file into the input folder")
    print(f"Agent will classify it automatically")
    print(f"Press Ctrl+C to stop")
    print(f"{'='*50}\n")
    
    event_handler = NewFileHandler()
    observer      = Observer()
    
    observer.schedule(event_handler, INPUT_DIR, recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nAgent stopped by user.")
        observer.stop()
    
    observer.join()

if __name__ == "__main__":
    start_watcher()