# ☁️ Multi-Service ECS Architecture

This repository contains the Infrastructure as Code (IaC) to deploy a highly available, containerized application on AWS using **Terraform** and **ECS Fargate**.

## 🏗️ Architecture Diagram

The following diagram illustrates the network flow, security boundaries, and service communication.

```mermaid
graph TD
    subgraph VPC ["☁️ VPC (10.0.0.0/16)"]
        style VPC fill:#f9f9f9,stroke:#333,stroke-width:2px
        
        subgraph Public_Subnets ["📂 Public Subnets (Multiple AZs)"]
            style Public_Subnets fill:#e1f5fe,stroke:#0277bd,stroke-dasharray: 5 5
            
            IGW("🌐 Internet Gateway")
            style IGW fill:#ffcc80,stroke:#ef6c00
            
            ALB[("⚖️ Application Load Balancer<br/>(Public Facing)")]
            style ALB fill:#81c784,stroke:#2e7d32
        end

        subgraph Security_Groups ["🛡️ Security Boundaries"]
            style Security_Groups fill:#fff3e0,stroke:#ef6c00,stroke-dasharray: 5 5

            subgraph ECS_Cluster ["📦 ECS Cluster (Fargate)"]
                style ECS_Cluster fill:#e8eaf6,stroke:#3f51b5
                
                subgraph Service_A_Group ["Service A"]
                    style Service_A_Group fill:#ffffff,stroke:#333
                    ServiceA["🐳 Service A Container<br/>Port: 5000<br/>Image: mohamedfarag96/service_a"]
                    style ServiceA fill:#b3e5fc,stroke:#0288d1
                end
                
                subgraph Service_B_Group ["Service B"]
                    style Service_B_Group fill:#ffffff,stroke:#333
                    ServiceB["🐳 Service B Container<br/>Port: 5001<br/>Image: mohamedfarag96/service_b"]
                    style ServiceB fill:#b3e5fc,stroke:#0288d1
                end
            end
        end

        CloudMap["🗺️ AWS Cloud Map<br/>(Internal DNS: service.local)"]
        style CloudMap fill:#e1bee7,stroke:#8e24aa
    end

    User("👤 User") --> |"HTTP:80"| ALB
    User --> |"HTTP:8080"| ALB
    
    ALB --> |"Rule: Port 80 -> Target Group A"| ServiceA
    ALB --> |"Rule: Port 8080 -> Target Group B"| ServiceB
    
    ServiceB -.-> |"Internal HTTP Request<br/>http://service-a.service.local:5000"| ServiceA
    
    IGW <--> Public_Subnets
```

---

## 📂 Project Structure

| File | Description |
|------|-------------|
| `main.tf` | **Provider Configuration**: Sets up AWS and required plugins. |
| `network.tf` | **Networking**: VPC, Subnets, Internet Gateway, and **Security Groups**. |
| `alb.tf` | **Load Balancing**: The ALB, Listeners (Port 80/8080), and Target Groups. |
| `ecs.tf` | **Compute**: ECS Cluster, Task Definitions (Docker images), and Services (Fargate). |
| `iam.tf` | **Permissions**: IAM Roles for ECS Execution (pull images) and Tasks (logs). |
| `outputs.tf` | **Outputs**: Displays useful information (like the Load Balancer URL) after deploy. |

---

## 🚀 Deployment Guide

### Prerequisites
1.  **Terraform**: [Install Terraform](https://developer.hashicorp.com/terraform/downloads) (v1.0+)
2.  **AWS CLI**: [Install AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) and configure credentials.

### Steps

1.  **Initialize**
    Downloads the necessary providers (AWS, TLS).
    ```bash
    terraform init
    ```

2.  **Plan**
    See what resources will be created before applying.
    ```bash
    terraform plan
    ```

3.  **Apply**
    Provision the infrastructure on AWS. Type `yes` to confirm.
    ```bash
    terraform apply
    ```

4.  **Access the App**
    After a successful apply, Terraform will output the `alb_dns_name`.
    - **Service A**: `http://<alb_dns_name>` (Default Page)
    - **Service B**: `http://<alb_dns_name>:8080` (Check `/` or `/hello`)

---

## 🛡️ Security Features

-   **VPC Isolation**: All resources reside within a dedicated Virtual Private Cloud.
-   **Security Groups (Firewalls)**:
    -   **ALB SG**: Allows inbound HTTP traffic from *anywhere* (0.0.0.0/0).
    -   **ECS SG**: Allows inbound traffic **ONLY** from the **ALB Security Group**. Direct access to containers from the internet is blocked.
-   **IAM Roles**:
    -   **Execution Role**: Least privilege role for ECS agent to pull images and push logs.
    -   **Task Role**: Role for the application code itself (currently minimal).

---

## 🧹 Cleanup

To remove all resources and avoid costs:

```bash
terraform destroy
```
