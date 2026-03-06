# src/dataset.py
import logging
from pathlib import Path
from typing import Dict, Tuple

import torch
from torch.utils.data import Dataset, random_split, Subset
import torchvision.transforms as T

from flwr_datasets import FederatedDataset
from flwr_datasets.partitioner import GroupedNaturalIdPartitioner

from src.exceptions import NovaKeyException
from src.logger import setup_logger

logger = setup_logger(__name__)

class FEMNISTPartition(Dataset):
    """Wrapper for flwr-datasets FEMNIST partition → PyTorch Dataset"""
    
    def __init__(self, partition, transform=None):
        self.partition = partition
        self.transform = transform

    def __len__(self):
        return len(self.partition)


    def __getitem__(self, idx):
        item = self.partition[idx]
        
        if isinstance(item, dict):
            img   = item['image']
            label = item['character']
        else:
            # fallback to tuple indexing
            img   = item[0]
            label = item[2]
            
        img = img.convert('L')
        if self.transform:
            img = self.transform(img)
            
        return img, label


def prepare_femnist_clients(
    config: dict,
    seed: int = 42
) -> Tuple[Dict[int, Dataset], Dict[int, Dataset]]:
    """
    Prepare FEMNIST client datasets with strong non-IID partitioning.
    
    Args:
        config: Dictionary with dataset settings (num_clients, cache_dir, group_size)
        seed: Random seed for reproducibility
    
    Returns:
        Tuple of (train_datasets_dict, val_datasets_dict)
        Keys = client_id (0 to num_clients-1)
    """
    try:
        cache_dir = Path(config['dataset']['cache_dir'])
        cache_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Loading FEMNIST with natural writer partitioning...")
        
        group_size = config['dataset'].get('group_size', 2)
        partitioner = GroupedNaturalIdPartitioner(
            partition_by="writer_id",
            group_size=group_size,
            mode="allow-smaller"
        )
        
        fds = FederatedDataset(
            dataset="flwrlabs/femnist",
            partitioners={"train": partitioner},
            cache_dir=str(cache_dir)
        )
        
        num_available = fds.partitioners["train"].num_partitions
        num_use = min(config['dataset']['num_clients'], num_available)
        
        logger.info(f"Available partitions: {num_available} | Using first {num_use}")
        
        transform = T.Compose([
            T.ToTensor(),
            T.Normalize((0.1307,), (0.3081,))
        ])
        
        client_train = {}
        client_val = {}
        
        generator = torch.Generator().manual_seed(seed)
        
        for cid in range(num_use):
            partition = fds.load_partition(cid, "train")
            full_ds = FEMNISTPartition(partition, transform=transform)
            
            train_size = int(0.8 * len(full_ds))
            val_size = len(full_ds) - train_size
            
            train_ds, val_ds = random_split(
                full_ds, [train_size, val_size], generator=generator
            )
            
            client_train[cid] = train_ds
            client_val[cid] = val_ds
            
            if cid == 0:
                logger.info(f"Client 0 example: {len(train_ds)} train / {len(val_ds)} val")
        
        logger.info("FEMNIST client preparation complete.")
        return client_train, client_val
    
    except Exception as e:
        raise NovaKeyException("Failed to prepare FEMNIST clients", original_exc=e) from e