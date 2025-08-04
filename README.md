# 🎯 Federated Sub-Model Training with Adaptive Padding

This repository implements a **custom Federated Learning strategy** using [Flower](https://flower.dev/) where:

- 🔄 Each client receives only a **sub-structure** (subset of layers) from the global model.
- 🧠 Clients **reconstruct a partial neural network** dynamically and train locally.
- 🧩 After training, each client **pads its partial model** back to the full global model size.
- 🧮 The server aggregates padded models, ensuring alignment across sub-models of varying depth.

---

## 📌 Key Features

- **Adaptive Partial Models:** Clients only train on selected segments (sub_indices) of the model.
- **Zero-Padding Strategy:** All returned models are reshaped to match the global architecture size, avoiding shape mismatch errors.
- **Cluster-aware Training:** Clients are grouped into clusters and receive model segments accordingly.
- **Global Aggregation:** Padded updates are safely aggregated to update the global model without dimensional conflicts.

---

## ⚙️ Project Structure

├── client.py # Custom client with sub-model and padding logic
├── server.py # Flower server handling clustering and aggregation
├── model.py # Full model architecture
├── utils.py # Utility functions (padding, flattening, etc.)
├── README.md

---

## 🚀 Quick Overview

1. **Model Partitioning:** The global model is logically divided into `N` virtual segments.
2. **Cluster Dispatching:** Each cluster of clients receives a specific set of segments.
3. **Local Training:** Clients pad received parameters to match the partial model, then train.
4. **Weight Restoration:** Trained weights are zero-padded to match full global model shape.
5. **Safe Aggregation:** The server sums aligned padded models to update the global weights.

---

## 📚 Technologies Used

- Python 3.10+
- PyTorch
- Flower (FL framework)
- NumPy

---

## 👤 Author

**Adim Boubaker** – [ENIT | +216318015🇹🇳]

---

## 🧪 Status

This is a research-driven prototype exploring efficient and flexible federated training with architectural constraints. Further extensions may include:

- Unlearning per segment
- Adaptive pruning
- Budget-aware model dispatching

---

## 📄 License

MIT License
