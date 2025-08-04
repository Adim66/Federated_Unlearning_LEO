import subprocess
import sys

num_clients = 4

processes = []
for i in range(num_clients):
    print(f"Lancement client #{i+1}")
    # Lance client.py dans un nouveau processus
    p = subprocess.Popen([sys.executable, "client.py"])
    processes.append(p)

# Optionnel : attendre que tous les clients se terminent (ici pas forcément utile)
for p in processes:
    p.wait()
