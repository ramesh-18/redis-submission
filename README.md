# Redis Cluster Lifecycle Tool

This tool provides a CLI interface to manage a 6-node Redis Cluster (3 masters + 3 replicas) using Ansible for orchestration. It supports provisioning, data seeding, status monitoring, and zero-downtime rolling upgrades.

## Prerequisites

- Python 3.x
- Ansible 2.14+
- Docker Engine or Podman
- `redis-py` library (installed automatically by setup script)

### Automated Setup
If you are on a fresh Linux (Ubuntu/Debian) or macOS machine, you can run the provided bootstrap script to install all prerequisites:
```bash
chmod +x setup.sh
./setup.sh
```

#### Troubleshooting Permissions
If you encounter "Permission denied" or SSH key errors, ensure the correct permissions are set:
```bash
chmod +x redis-tool
chmod 600 ansible/id_rsa
```

## Infrastructure Setup

The infrastructure is simulated using 6 Ubuntu containers with SSH access.

1.  Navigate to the `infra/` directory.
2.  Bring up the containers:
    ```bash
    # Works with both Docker and Podman
    docker-compose up -d --build
    # OR
    podman-compose up -d --build
    ```
    *Note: The `redis-tool` automatically detects the container runtime, preferring Podman if both are present.*

## Usage

The `redis-tool` script is the main entrypoint. If dependencies are missing, you can add `--auto-install` to have them installed automatically after confirmation.

### 1. Provision Cluster
Installs Redis from source and forms the cluster.
```bash
./redis-tool provision --version 7.0.15
```

### 2. Status
Prints the current topology and health of the cluster.
```bash
./redis-tool status
```

### 3. Seed Data
Generates 1000 keys with deterministic values and inserts them into the cluster.
```bash
./redis-tool data seed --keys 1000
```

### 4. Verify Data
Checks that all keys are present and their values are correct.
```bash
./redis-tool data verify
```

### 5. Rolling Upgrade
Performs a zero-downtime rolling upgrade to the target version.
```bash
./redis-tool upgrade --target-version 7.2.6
```
*Note: This command is idempotent; if all nodes are already running the target version, the tool will exit without performing any actions.*

### 6. Full Verification
Performs a comprehensive health check.
```bash
./redis-tool verify --full
```

## Rolling Upgrade Strategy

The tool implements a safe, zero-downtime rolling upgrade strategy:

1.  **Pre-flight checks:** Verifies cluster health and data integrity.
2.  **Upgrade Replicas:** Upgrades replica nodes one at a time. After each node, it waits for synchronization and verifies cluster state.
3.  **Upgrade Masters via Failover:**
    - Identifies the replica for each master.
    - Triggers a `CLUSTER FAILOVER` on the replica (which has already been upgraded).
    - The replica becomes the new master, and the old master becomes a replica.
    - Upgrades the old master (now a replica) to the target version.
    - This ensures the cluster is always available to serve requests.
4.  **Post-upgrade verification:** Runs a final data integrity check and status summary.

## Structured Logging

The tool maintains a detailed audit trail of all operations in `logs/operation.log`. Each command execution generates a JSON-structured log entry, which is useful for auditing and troubleshooting.

### Log Format
Each entry is stored as a single-line JSON object:
```json
{"timestamp": "ISO-8601", "command": "...", "action": "...", "status": "...", "details": {...}}
```

### Log Analysis
Since logs are stored in JSON format, you can easily analyze them using tools like `jq`:
```bash
# Find all failed operations
cat logs/operation.log | jq '. | select(.status == "fail")'
```

## Assumptions & Trade-offs

- **Static IPs:** Containers use fixed IPs on a dedicated network to simplify Ansible inventory management.
- **SSH Key:** A pre-generated SSH key is used for passwordless access between the host and containers.
- **Build from Source:** Redis is built from source to ensure exact versioning as requested.
- **Runtime detection:** The tool prioritizes the runtime where the containers are already running to avoid "Cluster not reachable" errors.

## Known Limitations

- **Network Conflicts:** The default subnet `10.20.0.0/24` may conflict with existing networks in some environments.
- **Internet Access:** Because the tool builds Redis from source, the host machine must have internet access to download the Redis source archive.
