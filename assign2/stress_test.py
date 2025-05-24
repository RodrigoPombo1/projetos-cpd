import subprocess
import threading
import time
import sys
import os
from datetime import datetime
import signal
import os

NUM_ROOMS = 30 # Number of rooms to create
NUM_CLIENTS = 50  # Increase as needed
CLIENT_SCRIPT = "./run_client.sh" if os.name != "nt" else "run_client.bat"

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def cleanup(*args):
    for proc in all_procs:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass

signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)


def interact_with_client(username, password, commands, room_name):
    proc = subprocess.Popen(
        [CLIENT_SCRIPT],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    def reader():
        for line in proc.stdout:
            print(f"[{timestamp()}] [{username}] [room: {room_name}] {line.strip()}")
    threading.Thread(target=reader, daemon=True).start()

    # Wait for prompt and send registration/login
    time.sleep(1)
    proc.stdin.write("registar\n")
    proc.stdin.flush()
    time.sleep(0.2)
    proc.stdin.write(f"{username}\n")
    proc.stdin.flush()
    time.sleep(0.2)
    proc.stdin.write(f"{password}\n")
    proc.stdin.flush()
    time.sleep(0.5)
    proc.stdin.write("login\n")
    proc.stdin.flush()
    time.sleep(0.2)
    proc.stdin.write(f"{username}\n")
    proc.stdin.flush()
    time.sleep(0.2)
    proc.stdin.write(f"{password}\n")
    proc.stdin.flush()
    time.sleep(0.5)

    # Send additional commands (e.g., create/join room, send messages)
    for cmd in commands:
        proc.stdin.write(cmd + "\n")
        proc.stdin.flush()
        time.sleep(0.3)

    # Optionally, close the client after some time
    time.sleep(2)
    proc.stdin.close()
    proc.terminate()

def main():
    threads = []
    for i in range(NUM_CLIENTS):
        username = f"user{i}"
        password = "testpass"
        room_name = f"room_{i % NUM_ROOMS}"  # Distribute users among 10 rooms
        msg_time = timestamp()
        commands = [
            f"CREATE_ROOM {room_name}",
            f"JOIN_ROOM {room_name}",
            f"SEND_MESSAGE Hello from {username} in {room_name} at [{msg_time}]"
        ]
        t = threading.Thread(target=interact_with_client, args=(username, password, commands, room_name))
        t.start()
        threads.append(t)
        time.sleep(0.1)  # Stagger starts

    for t in threads:
        t.join()
    
    os.system("pkill -f ChatClient")  # Ensure all client processes are killed

if __name__ == "__main__":
    main()