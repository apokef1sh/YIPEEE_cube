import os.path
import uuid
from pathlib import Path

print("Input a folder containing image files.")
folderpath = input(">").replace("\"", "")

directory = Path(folderpath)
for file_path in directory.glob("*.png"):
    print(file_path)
    p = Path(file_path)
    clean_name = p.stem.replace(".", "") + p.suffix
    if "." in p.stem:
        print(f"different, "+f"{p.parent}\\{clean_name}")
        if os.path.exists(f"{p.parent}\\{clean_name}"):
            exist_path = Path(f"{p.parent}\\{clean_name}")
            exist_path.unlink(missing_ok=True)
        p.rename(f"{p.parent}\\{clean_name}")
    print(clean_name)