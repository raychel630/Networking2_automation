
import unittest
from unittest.mock import patch, MagicMock

from connection_manager import load_devices, connect_to_device
from crud_operations import (
    delete_loopback,
    delete_vlan,
    get_device_by_name,
    create_loopback,
    create_vlan,
    update_interface_description,
    update_interface_state,
)


class TestCampusNet(unittest.TestCase):

    def setUp(self):
        self.device = {
            "name": "TEST",
            "device_type": "cisco_ios",
            "host": "192.0.2.1",
            "username": "admin",
            "password": "test"
        }

    def test_device_inventory(self):
        devices = load_devices()
        self.assertEqual(len(devices), 3)

    def test_device_selection(self):
        device = get_device_by_name("R1")
        self.assertIsNotNone(device)
        self.assertEqual(device["name"], "R1")

    def test_device_selection_case_insensitive(self):
        device = get_device_by_name("r1")
        self.assertIsNotNone(device)
        self.assertEqual(device["name"], "R1")

    def test_invalid_device_selection(self):
        device = get_device_by_name("UNKNOWN")
        self.assertIsNone(device)

    @patch("connection_manager.ConnectHandler")
    def test_connection_failure(self, mock_connect):
        mock_connect.side_effect = Exception("Simulated failure")
        result = connect_to_device(self.device)
        self.assertIsNone(result)

    @patch("crud_operations.connect_to_device")
    def test_create_loopback(self, mock_connect):
        connection = MagicMock()
        connection.send_command.return_value = (
            "Loopback10 10.10.10.1 YES manual up up"
        )
        mock_connect.return_value = connection

        create_loopback(
            self.device, "10", "10.10.10.1", "255.255.255.0"
        )

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("interface Loopback10", commands)
        self.assertIn("ip address 10.10.10.1 255.255.255.0", commands)
        connection.save_config.assert_called_once()
        connection.disconnect.assert_called_once()

    @patch("crud_operations.connect_to_device")
    def test_create_vlan(self, mock_connect):
        connection = MagicMock()
        connection.send_command.return_value = "20 STUDENTS active"
        mock_connect.return_value = connection

        create_vlan(self.device, "20", "STUDENTS")

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("vlan 20", commands)
        self.assertIn("name STUDENTS", commands)
        connection.save_config.assert_called_once()

    @patch("crud_operations.connect_to_device")
    def test_update_description(self, mock_connect):
        connection = MagicMock()
        connection.send_command.return_value = "Gi0/1 test-description"
        mock_connect.return_value = connection

        update_interface_description(
            self.device, "GigabitEthernet0/1", "test-description"
        )

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("description test-description", commands)
        connection.save_config.assert_called_once()

    @patch("crud_operations.connect_to_device")
    def test_update_interface_state(self, mock_connect):
        connection = MagicMock()
        connection.send_command.return_value = (
            "GigabitEthernet0/1 administratively down down"
        )
        mock_connect.return_value = connection

        update_interface_state(
            self.device, "GigabitEthernet0/1", "shutdown"
        )

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("shutdown", commands)
        connection.save_config.assert_called_once()


    @patch("builtins.input", return_value="yes")
    @patch("crud_operations.connect_to_device")
    def test_delete_loopback(self, mock_connect, mock_input):
        connection = MagicMock()
        connection.send_command.return_value = ""
        mock_connect.return_value = connection

        delete_loopback(self.device, "10")

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("no interface Loopback10", commands)
        connection.save_config.assert_called_once()
        connection.disconnect.assert_called_once()

    @patch("builtins.input", return_value="yes")
    @patch("crud_operations.connect_to_device")
    def test_delete_vlan(self, mock_connect, mock_input):
        connection = MagicMock()
        connection.send_command.return_value = "VLAN 30 not found"
        mock_connect.return_value = connection

        delete_vlan(self.device, "30")

        commands = connection.send_config_set.call_args[0][0]
        self.assertIn("no vlan 30", commands)
        connection.save_config.assert_called_once()
        connection.disconnect.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
