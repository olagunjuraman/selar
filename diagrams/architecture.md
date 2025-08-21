# Selar DevOps Assessment - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 AWS Cloud                                        │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                              EKS Cluster                                    │ │
│  │                                                                             │ │
│  │  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐     │ │
│  │  │   Worker Node 1  │    │   Worker Node 2  │    │   Worker Node 3  │     │ │
│  │  │                  │    │                  │    │                  │     │ │
│  │  │ ┌─────────────┐  │    │ ┌─────────────┐  │    │ ┌─────────────┐  │     │ │
│  │  │ │Sample API   │  │    │ │Sample API   │  │    │ │ Monitoring  │  │     │ │
│  │  │ │Pod          │  │    │ │Pod          │  │    │ │ Stack       │  │     │ │
│  │  │ └─────────────┘  │    │ └─────────────┘  │    │ └─────────────┘  │     │ │
│  │  └──────────────────┘    └──────────────────┘    └──────────────────┘     │ │
│  │                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐                │
│  │      VPC        │  │      ECR        │  │   CloudWatch    │                │
│  │  - Private      │  │  - Container    │  │  - Logs         │                │
│  │    Subnets      │  │    Registry     │  │  - Metrics      │                │
│  │  - Public       │  │                 │  │                 │                │
│  │    Subnets      │  │                 │  │                 │                │
│  │  - NAT Gateway  │  │                 │  │                 │                │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘                │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

                                    │
                                    │ Internet
                                    │
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              Local Development                                   │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                        Minikube / Kind Cluster                              │ │
│  │                                                                             │ │
│  │  ┌──────────────────┐    ┌──────────────────┐                              │ │
│  │  │   Local Node     │    │   Ingress        │                              │ │
│  │  │                  │    │   Controller     │                              │ │
│  │  │ ┌─────────────┐  │    │                  │                              │ │
│  │  │ │Sample API   │  │    │                  │                              │ │
│  │  │ │Pod          │  │    │                  │                              │ │
│  │  │ └─────────────┘  │    │                  │                              │ │
│  │  └──────────────────┘    └──────────────────┘                              │ │
│  │                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## CI/CD Pipeline Flow

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Developer     │───▶│   GitHub        │───▶│   GitHub        │───▶│   AWS EKS       │
│   Commits       │    │   Repository    │    │   Actions       │    │   Deployment    │
│                 │    │                 │    │                 │    │                 │
│ • Code Changes  │    │ • Triggers      │    │ • Test          │    │ • Helm Deploy   │
│ • Pull Request  │    │   Workflows     │    │ • Build         │    │ • Health Check  │
│ • Merge         │    │                 │    │ • Push to ECR   │    │ • Monitor       │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Data Flow

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client        │───▶│   Load Balancer │───▶│   Ingress       │───▶│   Sample API    │
│   Requests      │    │   (AWS NLB)     │    │   Controller    │    │   Pods          │
│                 │    │                 │    │                 │    │                 │
│ • HTTP/HTTPS    │    │ • SSL Term      │    │ • Routing       │    │ • Process       │
│ • API Calls     │    │ • Health Check  │    │ • Load Balance  │    │ • Response      │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
                                                                               │
                                                                               ▼
                                                   ┌─────────────────┐    ┌─────────────────┐
                                                   │   Prometheus    │    │   CloudWatch    │
                                                   │   Metrics       │    │   Logs          │
                                                   │                 │    │                 │
                                                   │ • CPU/Memory    │    │ • App Logs      │
                                                   │ • Request Rate  │    │ • Error Logs    │
                                                   │ • Latency       │    │ • Audit Logs    │
                                                   └─────────────────┘    └─────────────────┘
```

## Components Overview

### Infrastructure Layer
- **AWS VPC**: Isolated network environment with public/private subnets
- **EKS Cluster**: Managed Kubernetes control plane
- **Worker Nodes**: EC2 instances running application pods
- **ECR**: Container registry for Docker images
- **Security Groups**: Network-level security controls

### Application Layer
- **Sample API**: FastAPI application with health endpoints
- **Helm Charts**: Package management for Kubernetes deployments
- **Kustomize**: Configuration management for different environments
- **Ingress Controller**: NGINX-based traffic routing

### Observability Layer
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Metrics visualization and dashboards
- **CloudWatch**: Log aggregation and monitoring
- **Fluent Bit**: Log forwarding and processing

### CI/CD Layer
- **GitHub Actions**: Automated testing, building, and deployment
- **Terraform**: Infrastructure as Code
- **Docker**: Container building and packaging
- **kubectl/Helm**: Deployment automation

### Security
- **Network Policies**: Pod-to-pod communication controls
- **RBAC**: Role-based access control
- **Service Accounts**: Kubernetes identity management
- **AWS IAM**: Cloud resource permissions

## Environment Parity

The architecture maintains parity between local development and cloud environments:

### Local (Minikube/Kind)
- Same container images
- Same Kubernetes manifests
- Same Terraform patterns
- Simplified networking

### Cloud (AWS EKS)
- Production-grade infrastructure
- High availability setup
- Advanced monitoring
- Enterprise security controls

This design ensures consistent behavior across environments while providing appropriate scaling and security for production workloads.