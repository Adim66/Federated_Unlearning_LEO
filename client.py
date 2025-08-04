from typing import List, Tuple, Dict
import flwr as fl
import model
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import logging



logging.basicConfig(level=logging.DEBUG)
# ========== Données d'entraînement factices ==========
def load_data():
    # Simule des données MNIST-like
    x_train = torch.randn(100, 784)  # 100 exemples, 784 features
    y_train = torch.randint(0, 10, (100,))
    dataset = TensorDataset(x_train, y_train)
    return DataLoader(dataset, batch_size=16, shuffle=True)

# ========== Utilitaires pour manipuler les poids ==========
def set_weights(model: nn.Module, weights: List[np.ndarray]):
    with torch.no_grad():
        for param, w in zip(model.parameters(), weights):
            param.data = torch.tensor(w, dtype=param.dtype)

def get_weights(model: nn.Module) -> List[np.ndarray]:
    return [param.detach().numpy() for param in model.parameters()]

# ========== Entraînement local ==========
def train(model, dataloader, epochs=1):
    model.train()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    loss_fn = nn.CrossEntropyLoss()

    for _ in range(epochs):
        for x, y in dataloader:
            optimizer.zero_grad()
            output = model(x)
            loss = loss_fn(output, y)
            loss.backward()
            optimizer.step()

# ========== Client Flower ==========
class BudgetClient(fl.client.NumPyClient):
    def __init__(self):
        self.local_data = load_data()

    def build_partial_model(self,sub_indices: List[int]) -> nn.Module: 
    # Full architecture découpée en 10 segments logiques (indices 0 à 9)
    # Mapping des couches physiques (5 ici)
        full_layers = [
        nn.Linear(784, 256),  # 0
        nn.ReLU(),            # 1
        nn.Linear(256, 128),  # 2
        nn.ReLU(),            # 3
        nn.Linear(128, 10)    # 4
        ]

    # Définir les limites virtuelles
        start_idx = min(sub_indices)
        end_idx = max(sub_indices)

    # Calcule la proportion à prendre : (end - start + 1) / 10
        num_virtual_segments = 10
        model_depth = len(full_layers)

    # Étendre le segment sur les vraies couches : projeter [0-9] sur [0-4]
        f = int(start_idx * model_depth / num_virtual_segments)
        i = int((end_idx + 1) * model_depth / num_virtual_segments) - 1
        i = min(i, model_depth - 1)

        print(f"Building partial model from layer {f} to {i}")

        selected_layers = []

    # Toujours inclure la couche d'entrée
        if f > 0:
            selected_layers.append(full_layers[0])  # Linear(784, 256)
            f = max(f, 1)  # éviter de répéter la première couche

        selected_layers.extend(full_layers[f:i+1])

    # Ajouter la couche de sortie si on est à la fin
        if end_idx == 9 and i < model_depth - 1:
            selected_layers.append(full_layers[-1])  # Linear(128, 10)

        return nn.Sequential(*selected_layers)



    def fit(self, parameters, config):
        try:
            sub_indices_raw = config.get("sub_indices", "")
            sub_indices = list(map(int, sub_indices_raw.split(",")))
        
        # 1. Construire le modèle partiel en fonction des sous-indices
            model = self.build_partial_model(sub_indices)

        # 2. Injecter les poids reçus dans la structure attendue par ce modèle partiel
        #    (on suppose que `parameters` = poids plats pour sub_indices)
            all_weights = get_weights(model)
            updated_weights = []

            weight_idx = 0
            for i in range(len(all_weights)):
             if i in sub_indices:
                updated_weights.append(parameters[weight_idx])
                weight_idx += 1
             else:
                # Zéros pour les couches non incluses
                updated_weights.append(np.zeros_like(all_weights[i]))

            set_weights(model, updated_weights)
            print(f"🧠 [Client] Sub-model built with indices: {sub_indices}")
            print(f"📦 Received parameters: {len(parameters)} | Injected weights: {len(updated_weights)}")

        # 3. Entraîner le modèle
            train(model, self.local_data, epochs=config.get("epochs", 1))

        # 4. Extraire les poids uniquement des sous-indices (ceux réellement entraînés)
            trained_weights = get_weights(model)
            returned_weights = [trained_weights[i] for i in sub_indices]

            print("✅ fit completed successfully")
    
        except Exception as e:
          print("❌ Exception in fit:", e)
          returned_weights = parameters  # fallback pour éviter crash serveur

        print(f"📣 Client - Cluster {config.get('cluster_id', 'unknown')} : fit terminé")
        return returned_weights, len(self.local_data), {
        "cluster_id": config.get("cluster_id", "unknown"),
        "sub_indices": config.get("sub_indices", "")
    }



if __name__ == "__main__":
    fl.client.start_numpy_client(server_address="localhost:8080", client=BudgetClient())
# el solution nwalli nab3eth el model kamel lkol el lkol client , w selon sub indices na3tih mask , yefreewi 7asb el mask hedha houw ba3ed , 