def get_parameters():
    return [
        [0.0] * 10  # Un vecteur de poids factice
    ]

def set_parameters(parameters):
    pass  # Rien à faire ici pour un modèle factice

def train_model(parameters, epochs):
    # Simule un apprentissage local
    new_parameters = [[p + 0.1 for p in parameters[0]]]  # Juste une incrémentation
    return new_parameters, 10  # 10 exemples *
def evaluate_model(parameters):
    # Simule une évaluation locale
    loss = 0.5  # valeur factice
    accuracy = 0.8  # valeur factice
    return loss, accuracy