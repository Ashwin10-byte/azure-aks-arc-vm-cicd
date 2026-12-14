# Azure Hybrid CI/CD with GitHub Actions Runner Scale Set (`arc-runner-set`)

A hands-on hybrid CI/CD lab demonstrating how self-hosted GitHub Actions runners running as ephemeral Kubernetes pods (`arc-runner-set`) build and deploy a containerized Python HTTP service (`arc-demo-app`) onto an Azure Linux virtual machine (`vm-app-host`).

## Architecture & Deployment Flow

```mermaid
flowchart LR
    Dev["Developer / Cloud Shell<br/>(git push to main)"] --> GH["GitHub Repository<br/>(Ashwin10-byte/azure-arc-vm-cicd)"]
    GH -->|"Dispatches job"| ARC["ARC Runner Scale Set<br/>(arc-runner-set in AKS)"]
    ARC -->|"Ephemeral runner pod<br/>runs workflow"| ACR["Azure Container Registry<br/>(acrdec13)"]
    ARC -->|"az vm run-command invoke<br/>(Docker pull & run)"| VM["Azure VM: vm-app-host<br/>(eastus)"]
    ACR -->|"Pulls image<br/>azure-arc-vm-cicd:latest"| VM
    VM --- NSG["NSG Inbound Rules<br/>TCP 22 (SSH pri 300)<br/>TCP 80 (HTTP pri 310)"]
    Browser["Browser / curl<br/>[http://20.84.121.78/](http://20.84.121.78/)"] -->|"HTTP :80"| VM
```

## What the Application Does

`app.py` runs a lightweight Python `BaseHTTPRequestHandler` HTTP server listening on port `8080` inside the container, mapped to host port `80` (`0.0.0.0:80->8080/tcp`). On `GET /`, it returns plain text containing:

- A greeting (`Hello from Azure Hybrid CI/CD!`)
- The container hostname (`socket.gethostname()`)
- The requested path (`self.path`)

## Key Troubleshooting & Networking Notes

- **Python indentation (`IndentationError`):** Unindented blocks under `class Handler` and `if __name__ == "__main__":` caused container exits on startup (`ExitCode=1`). Validating with `python3 -m py_compile app.py` before pushing catches syntax/indentation issues early.
- **Cloud Shell vs. VM Docker daemon:** Running `docker ps` directly inside Azure Cloud Shell fails because Cloud Shell does not run a local Docker daemon; container inspection and runtime commands for `vm-app-host` are executed via `az vm run-command invoke`.
- **NSG rule priority conflicts:** Opening port `80` at priority `300` conflicted with the existing `SSH` rule (`SecurityRuleConflict`). Assigning an unused priority (`310`) allowed external HTTP traffic to `http://<public-ip>/`.
- **ICMP `ping` vs. HTTP access:** Azure blocks ICMP echo requests by default unless an NSG rule explicitly allows ICMP, so `100% packet loss` on `ping` can occur even when `http://<public-ip>/` loads over TCP port `80`.

## Lab Cleanup

To tear down the Azure resource group (`rg-arc-vm-cicd`) when finished:

```bash
az group delete --name rg-arc-vm-cicd --yes --no-wait
az group show --name rg-arc-vm-cicd --query "properties.provisioningState" -o tsv
```
