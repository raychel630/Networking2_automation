
from pathlib import Path
from datetime import datetime

from connection_manager import (
    load_devices,
    connect_to_device,
    disconnect_device
)


# Project backup directory
BASE_DIR = Path(__file__).resolve().parent
BACKUP_DIR = BASE_DIR / "backups"


def execute_read_command(device, command):
    """
    Connect to a device and execute a read-only show command.
    """

    connection = connect_to_device(device)

    if connection is None:
        return None

    try:
        print(f"\nExecuting: {command} on {device['name']}")

        output = connection.send_command(command)

        print("\n" + "=" * 60)
        print(f"DEVICE: {device['name']}")
        print(f"COMMAND: {command}")
        print("=" * 60)
        print(output)
        print("=" * 60)

        return output

    except Exception as error:
        print(f"ERROR reading {device['name']}: {error}")
        return None

    finally:
        disconnect_device(connection)


def read_interfaces():
    """
    Retrieve interface status from all devices.
    """

    devices = load_devices()

    for device in devices:
        execute_read_command(
            device,
            "show ip interface brief"
        )


def read_routing_table():
    """
    Retrieve routing table from all devices.
    """

    devices = load_devices()

    for device in devices:
        execute_read_command(
            device,
            "show ip route"
        )


def read_vlan_database():
    """
    Retrieve VLAN database from all devices.
    """

    devices = load_devices()

    for device in devices:
        execute_read_command(
            device,
            "show vlan brief"
        )


def backup_running_config():
    """
    Back up the running configuration of all devices
    into timestamped text files.
    """

    devices = load_devices()

    if not devices:
        print("No devices available for backup.")
        return

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    for device in devices:

        connection = connect_to_device(device)

        if connection is None:
            print(f"Backup skipped for {device['name']}.")
            continue

        try:
            print(f"\nBacking up {device['name']}...")

            configuration = connection.send_command(
                "show running-config",
                read_timeout=60
            )

            if not configuration.strip():
                print(f"WARNING: Empty configuration for {device['name']}.")
                continue

            filename = (
                f"{device['name']}_running_config_{timestamp}.txt"
            )

            backup_path = BACKUP_DIR / filename

            with open(
                backup_path,
                "w",
                encoding="utf-8"
            ) as backup_file:

                backup_file.write(configuration)

            print(f"SUCCESS: Backup created for {device['name']}.")
            print(f"Location: {backup_path}")

        except Exception as error:
            print(f"BACKUP ERROR for {device['name']}: {error}")

        finally:
            disconnect_device(connection)


if __name__ == "__main__":

    print("\n====================================")
    print("       CAMPUS-NET READ SYSTEM")
    print("====================================")

    print("[1] Read Interface Status")
    print("[2] Read Routing Table")
    print("[3] Read VLAN Database")
    print("[4] Backup Running Configurations")
    print("[5] Exit")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":
        read_interfaces()

    elif choice == "2":
        read_routing_table()

    elif choice == "3":
        read_vlan_database()

    elif choice == "4":
        backup_running_config()

    elif choice == "5":
        print("Exiting CAMPUS-NET READ System.")

    else:
        print("Invalid option. Please try again.")



# ==========================================
# CREATE OPERATIONS
# ==========================================

def get_device_by_name(device_name):
    """
    Find a network device using its name.
    """

    devices = load_devices()

    for device in devices:
        if device["name"].lower() == device_name.lower():
            return device

    print(f"ERROR: Device '{device_name}' not found.")
    return None


def create_loopback(device, loopback_id, ip_address, subnet_mask):
    """
    Create a new Loopback interface on a Cisco device.
    """

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        commands = [
            f"interface Loopback{loopback_id}",
            f"ip address {ip_address} {subnet_mask}",
            "no shutdown"
        ]

        print(f"\nCreating Loopback{loopback_id} on {device['name']}...")

        output = connection.send_config_set(commands)
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify the configuration
        print("\nVerifying Loopback interface...")

        verification = connection.send_command(
            f"show ip interface brief | include Loopback{loopback_id}"
        )

        print(verification)

        if f"Loopback{loopback_id}" in verification:
            print("\nSUCCESS: Loopback interface created and verified!")
        else:
            print("\nWARNING: Loopback interface could not be verified.")

    except Exception as error:
        print(f"CREATE ERROR: {error}")

    finally:
        disconnect_device(connection)


def create_vlan(device, vlan_id, vlan_name):
    """
    Create a new VLAN on a Cisco switch.
    """

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        commands = [
            f"vlan {vlan_id}",
            f"name {vlan_name}"
        ]

        print(f"\nCreating VLAN {vlan_id} on {device['name']}...")

        output = connection.send_config_set(commands)
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify VLAN creation
        print("\nVerifying VLAN...")

        verification = connection.send_command(
            f"show vlan id {vlan_id}"
        )

        print(verification)

        if str(vlan_id) in verification and vlan_name in verification:
            print("\nSUCCESS: VLAN created and verified!")
        else:
            print("\nWARNING: VLAN could not be verified.")

    except Exception as error:
        print(f"CREATE ERROR: {error}")

    finally:
        disconnect_device(connection)


# ==========================================
# UPDATE OPERATIONS
# ==========================================

def update_interface_ip(device, interface_name, ip_address, subnet_mask):
    """
    Update the IP address and subnet mask
    of an existing network interface.
    """

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        commands = [
            f"interface {interface_name}",
            f"ip address {ip_address} {subnet_mask}",
            "no shutdown"
        ]

        print(
            f"\nUpdating IP address of {interface_name} "
            f"on {device['name']}..."
        )

        output = connection.send_config_set(commands)
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify changes
        print("\nVerifying interface IP address...")

        verification = connection.send_command(
            f"show ip interface brief | include {interface_name}"
        )

        print(verification)

        if interface_name in verification and ip_address in verification:
            print("\nSUCCESS: Interface IP updated and verified!")
        else:
            print("\nWARNING: Updated IP could not be verified.")

    except Exception as error:
        print(f"UPDATE ERROR: {error}")

    finally:
        disconnect_device(connection)


def update_interface_description(device, interface_name, description):
    """
    Update the description of an existing interface.
    """

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        commands = [
            f"interface {interface_name}",
            f"description {description}"
        ]

        print(f"\nUpdating description of {interface_name}...")

        output = connection.send_config_set(commands)
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify changes
        print("\nVerifying interface description...")

        verification = connection.send_command(
            f"show interfaces {interface_name} description"
        )

        print(verification)

        if description in verification:
            print("\nSUCCESS: Interface description updated!")
        else:
            print("\nWARNING: Description could not be verified.")

    except Exception as error:
        print(f"UPDATE ERROR: {error}")

    finally:
        disconnect_device(connection)


def update_interface_state(device, interface_name, state):
    """
    Update an interface state to shutdown or no shutdown.
    """

    if state.lower() not in ["shutdown", "no shutdown"]:
        print("ERROR: Invalid state. Use shutdown or no shutdown.")
        return

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        commands = [
            f"interface {interface_name}",
            state.lower()
        ]

        print(f"\nUpdating {interface_name} state to {state}...")

        output = connection.send_config_set(commands)
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify changes
        print("\nVerifying interface state...")

        verification = connection.send_command(
            f"show ip interface brief | include {interface_name}"
        )

        print(verification)

        if verification.strip():
            print("\nInterface information retrieved.")
            print("Please check the Status and Protocol columns above.")

        else:
            print("\nWARNING: Interface state could not be verified.")

    except Exception as error:
        print(f"UPDATE ERROR: {error}")

    finally:
        disconnect_device(connection)



# ==========================================
# DELETE OPERATIONS
# ==========================================

def delete_loopback(device, loopback_id):
    """
    Delete an existing Loopback interface.
    Requires user confirmation before deletion.
    """

    confirmation = input(
        f"\nAre you sure you want to delete "
        f"Loopback{loopback_id} on {device['name']}? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Deletion cancelled.")
        return

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        command = f"no interface Loopback{loopback_id}"

        print(f"\nDeleting Loopback{loopback_id}...")

        output = connection.send_config_set([command])
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify deletion
        print("\nVerifying Loopback deletion...")

        verification = connection.send_command(
            f"show ip interface brief | include Loopback{loopback_id}"
        )

        if not verification.strip():
            print(
                f"SUCCESS: Loopback{loopback_id} "
                "was deleted and verified!"
            )
        else:
            print("WARNING: Loopback interface still exists.")
            print(verification)

    except Exception as error:
        print(f"DELETE ERROR: {error}")

    finally:
        disconnect_device(connection)


def delete_vlan(device, vlan_id):
    """
    Delete an existing VLAN from a Cisco switch.
    Requires user confirmation before deletion.
    """

    confirmation = input(
        f"\nAre you sure you want to delete "
        f"VLAN {vlan_id} on {device['name']}? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Deletion cancelled.")
        return

    connection = connect_to_device(device)

    if connection is None:
        return

    try:
        command = f"no vlan {vlan_id}"

        print(f"\nDeleting VLAN {vlan_id}...")

        output = connection.send_config_set([command])
        print(output)

        # Save configuration
        save_output = connection.save_config()
        print("\nConfiguration saved:")
        print(save_output)

        # Verify deletion
        print("\nVerifying VLAN deletion...")

        verification = connection.send_command(
            f"show vlan id {vlan_id}"
        )

        if (
            "not found" in verification.lower()
            or "not exist" in verification.lower()
            or "not active" in verification.lower()
        ):
            print(f"SUCCESS: VLAN {vlan_id} was deleted!")

        else:
            print("Please inspect the verification output:")
            print(verification)

    except Exception as error:
        print(f"DELETE ERROR: {error}")

    finally:
        disconnect_device(connection)
