import os
from pathlib import Path
from core.config import versions, RESOURCE_PACKS_DIR, EXPORTED_PACKS_DIR
from ToolRP.services.mc_models import add_new_model
from services.packs import (
    ensure_required_directories,
    create_resource_pack,
    get_pack,
    get_all_packs,
    get_namespace,
    export_pack,
)

def print_options(options):
    for key, value in options.items():
        print(f"{key}. {value[0]}")


def create_pack_menu():
    name = input("Enter the name of the new resource pack: ")
    for ver in versions.keys():
        print(f"- {ver}")
    version = input("Enter the Minecraft version (or leave blank for default): ")
    if not version:
        version = None  # Default to the latest version if no input is provided

    try:
        return create_resource_pack(name, version)
    except (FileExistsError, ValueError) as e:
        print(e)


def add_model_menu(resource_pack: Path, namespace: str):
    model_file_path = input("Enter the path to the model file (JSON): ")
    model_file = Path(model_file_path)
    item_name = input("Enter the name of the item to associate with this model: ")
    overwrite = (
        input("Do you want to overwrite the model if it already exists? (yes/no): ")
        .strip()
        .lower()
        == "yes"
    )
    try:
        add_new_model(namespace, resource_pack, model_file, item_name, overwrite)
    except (FileNotFoundError, FileExistsError, ValueError) as e:
        print(e)

edit_options = {
    1: ("Add a new model", add_model_menu),
    2: ("Exit", None),
}

def list_namespaces(resource_pack: Path):
    assets_dir = resource_pack / "assets"
    namespaces = [d.name for d in assets_dir.iterdir() if d.is_dir()]
    if not namespaces:
        print(
            f"No namespaces found in resource pack '{resource_pack.name}'. Please create a new namespace first."
        )
        return None
    for namespace in namespaces:
        print(f"- {namespace}")


def edit_resource_pack():
    packs = get_all_packs()
    if packs:
        for pack in packs:
            print(f"- {pack.name}")
    else:
        print("No resource packs found. Please create a new resource pack first.")
        return None  
    while True:
        name = input(
            "Enter the name of the resource pack to edit (or type 'exit' to leave): "
        )
        if name.lower() == "exit" or not name.strip():
            return name
        try:
            selected_pack = get_pack(name)
            break
        except FileNotFoundError:
            print(f"Resource pack '{name}' not found. Please try again.")

    if selected_pack:
        # Placeholder for editing logic
        print(f"Editing resource pack: {selected_pack.name}")
        while True:
            list_namespaces(selected_pack)
            try:
                namespace = input(
                    "Enter the name of the namespace to use or create (or type 'exit' to leave): "
                )
                if namespace.lower() == "exit":
                    print("Exiting edit mode.")
                    return None
                namespace = get_namespace(namespace, selected_pack)
                break
            except ValueError as e:
                print(e)

        print_options(edit_options)
        while True:
            try:
                choice: int = int(input("Enter your choice: "))
            except ValueError:
                print("Invalid input. Please enter a number.")
                continue

            if choice in edit_options.keys():
                if edit_options[choice][1] is None:
                    print("Exiting edit mode.")
                    break
                edit_options[choice][1](selected_pack, namespace)
                print_options(edit_options)
            else:
                print("Invalid choice. Please select a valid option.")

def export_menu():
    packs = get_all_packs()
    if packs:
        for pack in packs:
            print(f"- {pack.name}")
    while True:
        name = input(
            "Enter the name of the resource pack to export (or type 'exit' to leave): "
        )
        if name.lower() == "exit":
            print("Exiting export mode.")
            return None
        try:
            selected_pack = get_pack(name)
            break
        except FileNotFoundError as e:
            print(e)
    print(f"Exporting resource pack: {selected_pack.name}")
    try:
        exported_file = export_pack(selected_pack)
    except ValueError as e:
        print(e)
        return None
    print(
        f"Exported resource pack '{selected_pack.name}' as a zip file at: {exported_file}"
    )


def run_menu(options):
    print_options(options)
    while True:
        try:
            choice: int = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if choice in options.keys():
            if options[choice][1] is None:
                print("Bye!")
                break
            options[choice][1]()
            print_options(
                options
            )  # Show options again after executing the chosen function
        else:
            print("Invalid choice. Please select a valid option.")


options = {
    1: ("Create a new resource pack", create_pack_menu),
    2: ("Edit an existing resource pack", edit_resource_pack),
    3: ("Export a resource pack", export_menu),
    4: ("Exit", None),
}

if __name__ == "__main__":
    ensure_required_directories()
    print(
        "Welcome to ToolRP! This is a utility to creating and editing resource packs for Minecraft!"
    )
    try:
        run_menu(options)
    except (KeyboardInterrupt, EOFError):
        print("Bye!")
