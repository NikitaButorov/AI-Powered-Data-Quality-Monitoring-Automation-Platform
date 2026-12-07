from pathlib import Path


# Root directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent
CORRUPTED_DATA_DIR = BASE_DIR / "data" / "corrupted"

# Directory where generated datasets will be stored
DATA_DIR = BASE_DIR / "data" / "generated"

# Number of records
NUM_CUSTOMERS = 10_000
NUM_PRODUCTS = 500
NUM_SUPPLIERS = 100
NUM_ORDERS = 50_000

# Random seed
RANDOM_SEED = 42