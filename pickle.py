import pickle


def load_session(data):
    # Insecure deserialization
    return pickle.loads(data)
