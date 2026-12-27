from qdrant_client import QdrantClient
from config import QDRANT_URL, QDRANT_API_KEY

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    #timeout=30,
)

if __name__ == "__main__":
    print(client.get_collections())