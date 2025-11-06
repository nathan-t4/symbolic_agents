import os
import sys
import time
import webbrowser
import subprocess

def main():
    print("Starting client...")
    
    # Change to client directory and run npm dev
    client_dir = os.path.join(os.path.dirname(__file__), 'client')
    
    # Start npm dev in background
    if sys.platform == 'win32':
        subprocess.Popen(['npm', 'run', 'dev'], cwd=client_dir, shell=True, env=os.environ.copy())
    else:
        subprocess.Popen(['npm', 'run', 'dev'], cwd=client_dir, env=os.environ.copy())
    
    # Wait a bit for server to start, then open browser
    print("Waiting for server to start...")
    time.sleep(3)
    
    url = 'http://localhost:3000'
    print(f"Opening browser at {url}")
    webbrowser.open(url)
    
    print("\nPress Ctrl+C to stop the server")
    try:
        # Keep the script running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")

if __name__ == '__main__':
    main()