from pathlib import Path

PROJECT_NAME = "federated-novakey-prototype"

# Directory structure
directories = [
    "src",
    "configs",
    "notebooks",
    "tests",
    "report",
]

# Files to create
files = [
    "src/__init__.py",
    "src/config.py",
    "src/utils.py",
    "src/model.py",
    "src/client.py",
    "src/server.py",
    "src/dataset.py",
    "src/evaluation.py",
    "src/main.py",
    "configs/default.yaml",
    "Dockerfile",
    "requirements.txt",
    "README.md",
    "run.sh",
]

def create_structure():
    root = Path(PROJECT_NAME)

    # Create root directory
    root.mkdir(exist_ok=True)

    # Create subdirectories
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)

    # Create files
    for file in files:
        file_path = root / file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.touch(exist_ok=True)

    print(f"Project structure '{PROJECT_NAME}' created successfully.")

if __name__ == "__main__":
    create_structure()