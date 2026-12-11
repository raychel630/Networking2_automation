
import yaml
from pathlib import Path
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException
)
from paramiko.ssh_exception import SSHException


# Get the project directory
BASE_DIR = Path(__file__).resolve().parent

# YAML inventory location
INVENTORY_FILE = BASE_DIR / "devices.yaml"


def load_devices():
    """
    Load network device information from devices.yaml.
    """

    try:
        with open(INVENTORY_FILE, "r", encoding="utf-8") as file:
            inventory = yaml.safe_load(file)

        if not isinstance(inventory, dict):
            raise ValueError("Invalid YAML inventory format.")

        devices = inventory.get("devices", [])

        if not isinstance(devices, list) or not devices:
            raise ValueError("No network devices found in devices.yaml.")

        required_fields = [
            "name",
            "device_type",
            "host",
            "username",
            "password"
        ]

        for device in devices:
            for field in required_fields:
                if not device.get(field):
                    raise ValueError(
                        f"Missing '{field}' in device configuration."
                    )

        print(f"Successfully loaded {len(devices)} device(s).")
        return devices

    except FileNotFoundError:
        print("ERROR: devices.yaml file not found.")
    except yaml.YAMLError as error:
        print(f"ERROR: Invalid YAML format: {error}")
    except ValueError as error:
        print(f"ERROR: {error}")

    return []


def connect_to_device(device):
    """
    Establish an SSH connection to one network device.
    """

    connection_parameters = {
        "device_type": device["device_type"],
        "host": device["host"],
        "username": device["username"],
        "password": device["password"],
        "port": device.get("port", 22),
        "timeout": 15,
        "auth_timeout": 15,
        "banner_timeout": 15
    }

    if device.get("secret"):
        connection_parameters["secret"] = device["secret"]

    try:
        print(f"\nConnecting to {device['name']}...")

        connection = ConnectHandler(**connection_parameters)

        if device.get("secret"):
            connection.enable()

        print(f"SUCCESS: Connected to {device['name']}!")

        return connection

    except NetmikoTimeoutException:
        print(f"ERROR: Connection timeout on {device['name']}.")

    except NetmikoAuthenticationException:
        print(f"ERROR: Authentication failed on {device['name']}.")

    except SSHException as error:
        print(f"SSH ERROR on {device['name']}: {error}")

    except Exception as error:
        print(f"Unexpected error on {device['name']}: {error}")

    return None


def disconnect_device(connection):
    """
    Safely close an SSH connection.
    """

    if connection:
        try:
            connection.disconnect()
            print("SSH connection closed successfully.")

        except Exception as error:
            print(f"Error closing connection: {error}")
