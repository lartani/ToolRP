import pathlib
import json
from shutil import make_archive
from secrets import token_hex
from core.config import (
    make_mcmeta_template,
    versions,
    RESOURCE_PACKS_DIR,
    EXPORTED_PACKS_DIR,
)


def ensure_required_directories():
    dir_path = RESOURCE_PACKS_DIR
    if not dir_path.exists():
        dir_path.mkdir()
        print(f"Created required directory: {dir_path}")


def get_namespace(namespace: str, resource_pack: pathlib.Path):
    assets_dir = resource_pack / "assets"
    namespaces = [d.name for d in assets_dir.iterdir() if d.is_dir()]

    if not namespace:
        raise ValueError("Namespace cannot be empty. Please provide a valid namespace.")

    if namespace not in namespaces:
        new_namespace_dir = assets_dir / namespace
        new_namespace_dir.mkdir()

    return namespace


def create_resource_pack(name: str, version: str | None = None):
    pack_dir = RESOURCE_PACKS_DIR / name
    if pack_dir.exists():
        raise FileExistsError(
            f"Resource pack '{name}' already exists. Please choose a different name."
        )
    else:

        if not version:
            version = list(versions.keys())[
                0
            ]  # Default to the latest version if no input is provided

        if version not in versions:
            raise ValueError(
                f"Version '{version}' is not supported. Supported versions: {list(versions.keys())}"
            )

        pack_dir.mkdir()
        assets_dir = pack_dir / "assets"
        assets_dir.mkdir()

        minecraft_dir = assets_dir / "minecraft"
        minecraft_dir.mkdir()

        with open(pack_dir / "pack.mcmeta", "w") as f:
            f.write(
                json.dumps(
                    make_mcmeta_template(versions[version]["pack_format"]), indent=4
                )
            )

        return pack_dir


def get_pack(name: str):
    pack = RESOURCE_PACKS_DIR / name
    if not pack.exists():
        raise FileNotFoundError(f"Resource pack '{name}' does not exist.")
    return pack

def get_all_packs():
    packs = [path for path in RESOURCE_PACKS_DIR.iterdir() if path.is_dir()]
    if not packs:
        return None
    return packs

def export_pack(resource_pack: pathlib.Path, local: bool = True):
    if not resource_pack.is_dir():
        raise ValueError("Resource pack path must be a directory.")
    output_dir = EXPORTED_PACKS_DIR
    output_dir.mkdir(exist_ok=True, parents=True)
    if local:
        exported_pack_path = output_dir / f"{resource_pack.stem}"
    else:
        exported_pack_path = output_dir / f"{resource_pack.stem}_{token_hex(4)}"
        
    make_archive(str(exported_pack_path), "zip", root_dir=resource_pack)
    return str(exported_pack_path) + ".zip"