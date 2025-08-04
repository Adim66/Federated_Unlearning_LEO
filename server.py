import random
import time
import flwr as fl
import numpy as np
import torch.nn as nn
from typing import List, Optional, Tuple, Dict
from collections import defaultdict


# Fonction simple pour clusteriser sans sklearn en 3 groupes
def cluster_clients_by_budget(budgets: List[float], all_clients: List[fl.server.client_proxy.ClientProxy]) -> Dict[int, List[fl.server.client_proxy.ClientProxy]]:
    clusters = {0: [], 1: [], 2: []}
    for client, b in zip(all_clients, budgets):
        if b < 0.33:
            clusters[0].append(client)
        elif b < 0.66:
            clusters[1].append(client)
        else:
            clusters[2].append(client)
    return clusters

# Exemple de paramètres initiaux (liste de numpy arrays)
def get_initial_parameters() -> fl.common.Parameters:
    model = SimpleModel()
    # Convertir tous les poids en ndarrays
    weights = [param.detach().numpy() for param in model.state_dict().values()]
    return fl.common.ndarrays_to_parameters(weights)



def split_model_into_substructures(ndarrays: List[np.ndarray], num_parts: int):
    part_size = len(ndarrays) // num_parts
    substructures = []

    for i in range(num_parts):
        start = i * part_size
        end = len(ndarrays) if i == num_parts - 1 else (i + 1) * part_size
        substructures.append(ndarrays[start:end])
    return substructures



NUM_SUBSTRUCTURES = 2  # Nombre de sous-structures à créer
class SimpleModel(nn.Sequential):
    def __init__(self):
        super().__init__(
            nn.Linear(784, 256),  # Layer 0
            nn.ReLU(),            # Layer 1
            nn.Linear(256, 128),  # Layer 2
            nn.ReLU(),            # Layer 3
            nn.Linear(128, 10)    # Layer 4
        )
class CustomStepStrategy(fl.server.strategy.FedAvg):

    def configure_fit(
        self,
        server_round: int,
        parameters: fl.common.Parameters,
        client_manager: fl.server.client_manager.ClientManager,
    ) -> List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitIns]]:
        all_clients = list(client_manager.all().values())
        if not all_clients:
            print("[Warning] Aucun client disponible pour ce round.")
            return []

        # Générer budgets aléatoires [0,1]
        budgets = [random.random() for _ in all_clients]
        print(f"[Round {server_round}] Budgets générés : {budgets}")
        # Clustering
        clusters = cluster_clients_by_budget(budgets, all_clients)
        #print(f"Taille des paramètres : {len(parameters)}")
        print(f"\n[Round {server_round}] Budgets clients :")
        for i, (client, budget) in enumerate(zip(all_clients, budgets)):
            print(f"  Client {i} - id={client.cid} budget={budget:.2f}")

        print("Clusters:")
        for cid, cluster in clusters.items():
            print(f"  Cluster {cid}: {len(cluster)} clients")

        # Regrouper tous les clients non vides pour entraînement (ou sélection par cluster ici)
        selected_clients = []
        for cluster_clients in clusters.values():
            if cluster_clients:
                selected_clients.extend(cluster_clients)

        if not selected_clients:
            print("[Warning] Aucun client sélectionné après clustering.")
            return []
        # fy clusters 3anna tous les clients per cluster 
        # Préparer FitIns lenna besh ysir el identifications de ai selon le budget , on prend chaque cluster on selectionne w pour cluster i , on devisie w en des aj puis en les envioue selon fitns(params**)
        fit_instructions: List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitIns]] = []
        print("paramssssssssssssssssssssssssssssssssssssssssssssssssssssssss")
        

        weights = fl.common.parameters_to_ndarrays(parameters)
        print(f"[DEBUG] Round weights: {[w.shape for w in weights]}")



        substructures = split_model_into_substructures(weights, NUM_SUBSTRUCTURES)
        print(f"[DEBUG] Nombre total de sous-structures générées : {len(substructures)}")
        print(f"[DEBUG] Exemple de forme des tenseurs dans le bloc 0 : {[t.shape for t in substructures[0]]}")

        for cluster_id, cluster_clients in clusters.items():
             if not cluster_clients:
                continue

             num_clients = len(cluster_clients)
             client_shares = []
             print("***************************************************")
            # Calcul du nombre de sous-structures que chaque client peut gérer
             for i, client in enumerate(cluster_clients):
                 budget = budgets[all_clients.index(client)]
                 share = max(1, int((1 - budget) * NUM_SUBSTRUCTURES))  # au moins 1 bloc
                 client_shares.append((client, share))

        # Répartition des blocs entre clients (sans chevauchement)
             current_idx = 0
             for client, share in client_shares:
                 if current_idx >= NUM_SUBSTRUCTURES:
                   break  # plus rien à attribuer

                 end_idx = min(current_idx + share, NUM_SUBSTRUCTURES)
                 assigned_blocks = substructures[current_idx:end_idx]
                 if isinstance(assigned_blocks[0], list):
                   tensors = [tensor for block in assigned_blocks for tensor in block]
                 else:
                  tensors = assigned_blocks
            # Fusionner les blocs attribués à ce client
                 client_parameters = fl.common.ndarrays_to_parameters(tensors)
                 print(f"Client {client.cid} - Cluster {cluster_id} : {len(assigned_blocks)} blocs attribués")
                 config = {
    "cluster_id": cluster_id,
    "sub_indices": ",".join(map(str, list(range(current_idx, end_idx))))
}

                 print(config)
                 fit_instructions.append((client, fl.common.FitIns(client_parameters, config)))
                 print(len(fit_instructions))
                 current_idx = end_idx
        print(f"[DEBUG] Nombre total de clients sélectionnés pour fit: {len(fit_instructions)}")
        for client, ins in fit_instructions:
         print(f"  -> Client {client.cid}, config: {ins.config}")

        return fit_instructions
   # The following block is commented out because it is unused and causes indentation errors.
   # def configure_fit(
   #     self,
   #     server_round: int,
   #     parameters: fl.common.Parameters,
   #     client_manager: fl.server.client_manager.ClientManager,
   # ) -> List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitIns]]:
   #
   #     # Récupérer tous les clients connectés
   #     all_clients = list(client_manager.all().values())
   #
   #     # Configuration simple pour chaque client
   #     fit_config = {
   #         "round": server_round,
   #         "epochs": 1,
   #     }
   #
   #     # Créer une liste d'instructions de fit pour tous les clients
   #     fit_instructions: List[Tuple[fl.server.client_proxy.ClientProxy, fl.common.FitIns]] = []
   #     for client in all_clients:
   #         ins = fl.common.FitIns(parameters, fit_config)
   #         fit_instructions.append((client, ins))
   #
   #     return fit_instructions
    
    
  

def pad_to_shape(arr, target_shape):
    padded = np.zeros(target_shape, dtype=arr.dtype)
    slices = tuple(slice(0, min(s, t)) for s, t in zip(arr.shape, target_shape))
    padded[slices] = arr[slices]
    return padded

# Exemple : forme des poids du modèle global (PyTorch/Keras -> à adapter selon ton modèle réel)
GLOBAL_MODEL_SHAPE_LIST = [
    (784, 128),
    (128,),
    (128, 64),
    (64,),
    (64, 10),
    (10,)
]
def verify_cluster_shapes(clusters_results, global_shape_list):
    for cluster_id, cluster_data in clusters_results.items():
        for padded_weights, _ in cluster_data:
            for i, (weight, target_shape) in enumerate(zip(padded_weights, global_shape_list)):
                if weight.shape != target_shape:
                    print(f"[Erreur] Cluster {cluster_id} | Tenseur {i} : shape {weight.shape} ≠ attendu {target_shape}")
                    return False
    return True

def aggregate_fit(self, server_round, results, failures):
      print("d5alnaaaaaaaaaaaaaaaaaaaa ll agggggggg")
      if not results:
        return None, {}

    # Initialiser les clusters (dictionnaire : cluster_id -> liste de (weights, num_examples, sub_indices))
      clusters_results = {}
      print(f"clientttttttttttttttttttttttttttttttttttts :{len(results)}")
      print(type(results[0][1]))
    # Récupérer les résultats par cluster
      for _, fit_res in results:
        # Extraire sub_indices et cluster_id du config envoyé par client
        sub_indices = fit_res.metrics.get("sub_indices")
        print("PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP")

        print(fit_res.metrics)
        
        cluster_id = fit_res.metrics.get("cluster_id")
        weights = fl.common.parameters_to_ndarrays(fit_res.parameters)

        if cluster_id not in clusters_results:
            clusters_results[cluster_id] = []

        clusters_results[cluster_id].append((weights, fit_res.num_examples, sub_indices))
        print("SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS")
      # Reshape/Padding: uniformiser les poids de tous les clients selon la forme globale
        for cluster_id in clusters_results:
            new_cluster_data = []
            for weights, num_examples, sub_indices in clusters_results[cluster_id]:
            # Créer un vecteur de poids complet (même taille que GLOBAL_MODEL_SHAPE_LIST)
              padded_weights = []
              weight_idx = 0
              for i, target_shape in enumerate(GLOBAL_MODEL_SHAPE_LIST):
                 if isinstance(sub_indices, str):
                   sub_indices = list(map(int, sub_indices.split(",")))

                 if i in sub_indices:
                  original_weight = weights[weight_idx]
                  padded_weight = pad_to_shape(original_weight, target_shape)
                  padded_weights.append(padded_weight)
                  weight_idx += 1
                 else:
                # Ajouter un tableau de zéros de la taille attendue
                    print("avannnnnnnnt")
                    print(weights.shape, target_shape)
                    padded_weights.append(np.zeros(target_shape, dtype=np.float32))
                    print("avannnnnnnnt")
                    print(weights.shape, target_shape)

              new_cluster_data.append((padded_weights, num_examples))

    # Remplace les anciens tuples avec les versions "padded"
            clusters_results[cluster_id] = new_cluster_data
      if not verify_cluster_shapes(clusters_results, GLOBAL_MODEL_SHAPE_LIST):
        print("❌ Certains tenseurs n'ont pas la bonne forme.")
      else:
        print("✅ Tous les tenseurs ont la bonne forme.")

      aggregated_clusters = {}
      for cluster_id, cluster_data in clusters_results.items():
        # On assume NUM_SUBSTRUCTURES est connu (nombre total de sous-structures dans le modèle)
        # Initialisation : une liste pour accumuler les sommes pondérées, None si non reçu
        weighted_sums = [None] * NUM_SUBSTRUCTURES
        counts = [0] * NUM_SUBSTRUCTURES

        for weights, num_examples, sub_indices in cluster_data:
            sub_indices = list(map(int, sub_indices.split(",")))  # Convertir en liste d'entiers
            for i, idx in enumerate(sub_indices):
                weighted = weights[i] * num_examples
                if weighted_sums[idx] is None:
                    weighted_sums[idx] = weighted
                else:
                    weighted_sums[idx] += weighted
                counts[idx] += num_examples

        # Calcul moyenne pondérée par sous-structure
        for i in range(NUM_SUBSTRUCTURES):
            if weighted_sums[i] is not None:
                weighted_sums[i] /= counts[i]

        aggregated_clusters[cluster_id] = weighted_sums

    # Maintenant, agréger globalement tous les clusters pour reconstruire le modèle complet
    # Par exemple, moyenne simple des clusters pondérée par nombre total d'exemples de chaque cluster
      total_examples = 0
      for cluster_id in aggregated_clusters:
        total_examples += sum(counts)  # total exemples pour ce cluster (à ajuster selon ta logique)

    # Initialiser la somme pondérée globale
      global_weight_sums = [None] * NUM_SUBSTRUCTURES

    # Ponderation clusters selon nb d'exemples (ici simplifié, adapte selon ton calcul réel)
      for cluster_id, cluster_weights in aggregated_clusters.items():
        # Ici on pourrait utiliser un poids proportionnel à la taille du cluster
        # Par exemple pondérer chaque cluster également ou selon counts cluster (à adapter)
        cluster_weight = 1 / len(aggregated_clusters)

        for i, w in enumerate(cluster_weights):
            if w is None:
                continue
            weighted_w = w * cluster_weight
            if global_weight_sums[i] is None:
                global_weight_sums[i] = weighted_w
            else:
                global_weight_sums[i] += weighted_w

    # Transformer global_weight_sums en Parameters pour retourner au serveur
      # Remplacer les None par des tableaux de zéros de la même forme que les autres poids
        for i, w in enumerate(global_weight_sums):
            if w is None:
                # Remplace par un tableau de zéros de la même forme que le premier poids non-None
                for ref in global_weight_sums:
                    if ref is not None:
                        global_weight_sums[i] = np.zeros_like(ref)
                        break
      aggregated_parameters = fl.common.ndarrays_to_parameters(global_weight_sums)
      return aggregated_parameters, {}




    

    

   
if __name__ == "__main__":
    initial_parameters = get_initial_parameters()
    weights = fl.common.parameters_to_ndarrays(initial_parameters)  
    print(f"Taille des paramètres : {len(weights)}")
    # 🔸 Afficher un exemple de poids initiaux
    


    strategy = CustomStepStrategy(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=1,
        min_evaluate_clients=1,
        min_available_clients=2,
        initial_parameters=initial_parameters,
    )
        
  
    print("Démarrage du serveur Flower avec stratégie personnalisée...")
    fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(num_rounds=4),
        strategy=strategy,
    )
