
from connection_manager import load_devices

from crud_operations import (
    read_interfaces,
    read_routing_table,
    read_vlan_database,
    backup_running_config,
    get_device_by_name,
    create_loopback,
    create_vlan,
    update_interface_ip,
    update_interface_description,
    update_interface_state,
    delete_loopback,
    delete_vlan
)


def display_devices():
    """Display all available network devices."""

    devices = load_devices()

    print("\n========== AVAILABLE DEVICES ==========")

    for device in devices:
        print(f"- {device['name']} ({device['host']})")

    return devices


def select_device():
    """Allow the user to select a network device."""

    devices = display_devices()

    if not devices:
        return None

    name = input("\nEnter device name: ").strip()

    return get_device_by_name(name)


def create_menu():
    """Display CREATE operation menu."""

    print("\n========== CREATE OPERATIONS ==========")
    print("[1] Create Loopback Interface")
    print("[2] Create VLAN")
    print("[3] Back to Main Menu")

    choice = input("\nSelect option: ").strip()

    if choice == "1":
        device = select_device()

        if device:
            loopback_id = input("Loopback ID: ").strip()
            ip = input("IP Address: ").strip()
            mask = input("Subnet Mask: ").strip()

            create_loopback(device, loopback_id, ip, mask)

    elif choice == "2":
        device = select_device()

        if device:
            vlan_id = input("VLAN ID: ").strip()
            vlan_name = input("VLAN Name: ").strip()

            create_vlan(device, vlan_id, vlan_name)

    elif choice == "3":
        return

    else:
        print("Invalid option.")


def read_menu():
    """Display READ operation menu."""

    print("\n========== READ OPERATIONS ==========")
    print("[1] Read Interface Status")
    print("[2] Read Routing Table")
    print("[3] Read VLAN Database")
    print("[4] Backup Running Configurations")
    print("[5] Back to Main Menu")

    choice = input("\nSelect option: ").strip()

    if choice == "1":
        read_interfaces()

    elif choice == "2":
        read_routing_table()

    elif choice == "3":
        read_vlan_database()

    elif choice == "4":
        backup_running_config()

    elif choice == "5":
        return

    else:
        print("Invalid option.")


def update_menu():
    """Display UPDATE operation menu."""

    print("\n========== UPDATE OPERATIONS ==========")
    print("[1] Update Interface IP")
    print("[2] Update Interface Description")
    print("[3] Update Interface State")
    print("[4] Back to Main Menu")

    choice = input("\nSelect option: ").strip()

    if choice == "1":
        device = select_device()

        if device:
            interface = input("Interface Name: ").strip()
            ip = input("New IP Address: ").strip()
            mask = input("New Subnet Mask: ").strip()

            update_interface_ip(device, interface, ip, mask)

    elif choice == "2":
        device = select_device()

        if device:
            interface = input("Interface Name: ").strip()
            description = input("New Description: ").strip()

            update_interface_description(
                device, interface, description
            )

    elif choice == "3":
        device = select_device()

        if device:
            interface = input("Interface Name: ").strip()

            print("[1] Shutdown")
            print("[2] No Shutdown")

            state_choice = input("Select state: ").strip()

            if state_choice == "1":
                state = "shutdown"
            elif state_choice == "2":
                state = "no shutdown"
            else:
                print("Invalid state.")
                return

            update_interface_state(device, interface, state)

    elif choice == "4":
        return

    else:
        print("Invalid option.")


def delete_menu():
    """Display DELETE operation menu."""

    print("\n========== DELETE OPERATIONS ==========")
    print("[1] Delete Loopback Interface")
    print("[2] Delete VLAN")
    print("[3] Back to Main Menu")

    choice = input("\nSelect option: ").strip()

    if choice == "1":
        device = select_device()

        if device:
            loopback_id = input("Loopback ID: ").strip()

            delete_loopback(device, loopback_id)

    elif choice == "2":
        device = select_device()

        if device:
            vlan_id = input("VLAN ID: ").strip()

            delete_vlan(device, vlan_id)

    elif choice == "3":
        return

    else:
        print("Invalid option.")


def main():
    """Main CAMPUS-NET application."""

    while True:

        print("\n" + "=" * 45)
        print("              CAMPUS-NET")
        print("   Network Device Management System")
        print("=" * 45)

        print("[1] CREATE Operations")
        print("[2] READ Operations")
        print("[3] UPDATE Operations")
        print("[4] DELETE Operations")
        print("[5] View Network Devices")
        print("[6] Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            create_menu()

        elif choice == "2":
            read_menu()

        elif choice == "3":
            update_menu()

        elif choice == "4":
            delete_menu()

        elif choice == "5":
            display_devices()

        elif choice == "6":
            print("\nThank you for using CAMPUS-NET!")
            break

        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()
