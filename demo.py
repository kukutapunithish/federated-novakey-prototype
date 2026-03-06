# demo.py (updated)
import yaml
from pathlib import Path

from src.dataset import prepare_femnist_clients
from src.logger import setup_logger

logger = setup_logger(__name__)

if __name__ == "__main__":
    config_path = Path("configs/default.yaml")
    if config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f)
    else:
        config = {"dataset": {"num_clients": 50, "cache_dir": "../data/femnist/cache"}}

    logger.info("Testing dataset preparation...")
    train_dict, val_dict = prepare_femnist_clients(config)

    n = len(train_dict)
    print(f"Loaded {n} clients")
    print(f"Client 0 train size: {len(train_dict[0])}")
    print(f"Client 0 val size:   {len(val_dict[0])}")

    img, lbl = train_dict[0][0]
    print(f"Sample: shape={img.shape}, label={lbl}")