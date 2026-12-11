# CAMPUS-NET — Integrated EVE-NG topology

This package combines the CAMPUS-NET Python CRUD/SSH automation project with
`Campus_Network_Studere.unl`.

## Topology mapping read from the supplied `.unl`

| Device | Interface / role | IP shown in lab annotations |
|---|---|---|
| SW1 | VLAN 1 management SVI (inferred from the `VLAN 1` annotation) | `10.180.85.241/24` |
| R1 | FastEthernet0/0 | `10.180.85.242/24` |
| R2 | FastEthernet0/0 | `10.180.85.243/24` |

The lab contains R1 (Cisco 3725 Dynamips), R2 (Cisco 3725 Dynamips), and SW1
(IOL Layer 2). SW1 e0/0 connects to Cloud0; e0/1 and e0/2 connect to R1 and
R2 respectively through the lab's bridge networks.

## Important before running

1. Open/import `topology/Campus_Network_Studere.unl` in the EVE-NG environment
   that has the referenced Cisco images installed.
2. Start all three nodes.
3. Configure the addresses above on the matching interfaces/SVI, if they are
   not already configured. The `.unl` annotations identify the intended IPs;
   the lab file itself does not embed startup configurations.
4. Ensure the EVE-NG Cloud0 / pnet0 path makes the `10.180.85.0/24` network
   reachable from the machine running this Python project. The `.unl` file
   alone cannot guarantee host-to-lab reachability.
5. Enable SSH on each device, create the `admin` account, and configure an
   enable secret. Netmiko needs SSH access; console access is not used here.
6. Edit `devices.yaml`: replace `CHANGE_ME` with the actual credentials. Do not
   commit real passwords to a public repository.

## Run

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Verify connectivity first

From the computer running the automation, test reachability to:
- `10.180.85.241` (SW1)
- `10.180.85.242` (R1)
- `10.180.85.243` (R2)

Then test TCP port 22 / SSH. If the host cannot reach these addresses, fix the
EVE-NG Cloud0/pnet0 bridge and routing first; changing Python code will not
solve a network-path problem.

## Notes

- `SW1` is configured as `cisco_ios` in Netmiko, appropriate for Cisco IOL
  when it presents a Cisco IOS CLI.
- The automation project sends configuration commands for CRUD operations.
  Use these only on the intended lab devices.
- VLAN 1 address `10.180.85.241/24` is treated as SW1's management address
  based on the supplied topology annotation; confirm that an `interface vlan 1`
  SVI is configured and up on SW1.
- Credentials remain placeholders intentionally.
