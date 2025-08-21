# Selar DevOps Take-Home Assessment

A complete cloud-native delivery platform demonstrating infrastructure as code, CI/CD pipelines, Kubernetes deployment, and observability for a sample API service.

## Overview

This project implements a production-ready deployment pipeline that provisions AWS EKS infrastructure with Terraform and deploys a containerized FastAPI application. The solution provides both cloud (AWS EKS) and local (Minikube/Kind) deployment options with identical patterns.

## Architecture

![Architecture Diagram](diagrams/architecture.md)

The solution consists of:
- **Infrastructure**: EKS cluster, VPC, ECR registry provisioned with Terraform
- **Application**: FastAPI sample service with health endpoints
- **CI/CD**: GitHub Actions workflows for testing, building, and deployment
- **Observability**: Prometheus, Grafana, and CloudWatch monitoring
- **Security**: Network policies, RBAC, and AWS IAM integration

## Project Structure

```
.
├── apps/
│   └── sample-api/          # FastAPI application
│       ├── src/             # Application source code
│       ├── tests/           # Unit tests
│       ├── Dockerfile       # Container definition
│       └── requirements.txt # Python dependencies
├── deploy/
│   ├── helm/                # Helm charts
│   ├── kustomize/           # Kustomize configurations
│   ├── networking/          # Network policies and ingress
│   └── observability/       # Monitoring setup
├── infra/
│   ├── modules/             # Terraform modules (VPC, EKS, ECR)
│   ├── envs/                # Environment-specific configurations
│   ├── main.tf              # Main Terraform configuration
│   └── outputs.tf           # Infrastructure outputs
├── modules/
│   └── local-k8s/           # Local Kubernetes Terraform module
├── pipelines/
│   └── github-actions/      # CI/CD workflows
└── diagrams/
    └── architecture.md      # Architecture documentation
```

## Prerequisites

### For AWS Deployment
- AWS CLI configured with appropriate permissions
- Terraform >= 1.6.0
- kubectl
- Helm >= 3.0
- Docker

### For Local Deployment
- Docker
- Minikube or Kind
- kubectl
- Terraform >= 1.6.0

## Quick Start

### 1. Local Development Setup

#### Using Minikube

# Start Minikube cluster
minikube start --cpus=4 --memory=8192

# Enable ingress addon
minikube addons enable ingress

# Build the application image
cd apps/sample-api
docker build -t selar-sample-api:latest .

# Load image into Minikube
minikube image load selar-sample-api:latest

# Deploy using Terraform
cd ../../modules/local-k8s
terraform init
terraform apply -auto-approve

# Verify deployment
kubectl get pods
kubectl get services
kubectl get ingress

# Access the application
minikube service selar-sample-api
```

#### Using Kind

# Create Kind cluster
kind create cluster --name selar-local

# Build and load image
cd apps/sample-api
docker build -t selar-sample-api:latest .
kind load docker-image selar-sample-api:latest --name selar-local

# Install NGINX Ingress Controller
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml

# Deploy application
cd ../../modules/local-k8s
terraform init
terraform apply -auto-approve

# Port forward to access
kubectl port-forward service/selar-sample-api 8080:80
```

#### Alternative: Using Kustomize

# Deploy to local environment
kubectl apply -k deploy/kustomize/overlays/local

# Check deployment status
kubectl get all -l app=selar-sample-api
```

### 2. AWS EKS Deployment

#### Setup AWS Infrastructure

# Configure AWS credentials
aws configure

# Initialize and apply Terraform
cd infra
terraform init
terraform apply -var-file="envs/prod/terraform.tfvars"

# Update kubeconfig
aws eks update-kubeconfig --region us-west-2 --name selar-eks-prod
```

#### Deploy Application

# Install NGINX Ingress Controller
kubectl apply -f deploy/networking/nginx-ingress.yaml

# Deploy application using Helm
helm upgrade --install selar-sample-api deploy/helm/sample-api \
  --namespace prod \
  --create-namespace \
  --set image.repository=YOUR_ECR_REPOSITORY_URL \
  --set image.tag=latest

# Or using Kustomize
kubectl apply -k deploy/kustomize/overlays/prod
```

#### Setup Monitoring

# Deploy Prometheus and Grafana
kubectl apply -f deploy/observability/prometheus.yaml

# Deploy logging stack
kubectl apply -f deploy/observability/logging.yaml

# Apply monitoring configurations
kubectl apply -f deploy/observability/alerts.yaml
kubectl apply -f deploy/observability/service-monitor.yaml
```

## CI/CD Pipeline

### GitHub Actions Setup

1. **Configure Repository Secrets:**
   ```
   AWS_ACCESS_KEY_ID
   AWS_SECRET_ACCESS_KEY
   ECR_REGISTRY
   ```

2. **Workflows:**
   - `ci.yml`: Runs tests, builds, and pushes images on every commit
   - `deploy.yml`: Deploys to EKS on main branch merges
   - `local-deploy.yml`: Manual deployment to local clusters

3. **Pipeline Flow:**
   ```
   Code Push → Tests → Build → Push to ECR → Deploy to EKS → Health Check
   ```

### Manual Deployment Commands


# Build and test locally
cd apps/sample-api
docker build -t selar-sample-api:latest .
docker run -d -p 8000:8000 selar-sample-api:latest

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/users

# Push to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin YOUR_ECR_URI
docker tag selar-sample-api:latest YOUR_ECR_URI/selar-sample-api:latest
docker push YOUR_ECR_URI/selar-sample-api:latest
```

## Application Endpoints

- **Health Check**: `GET /health`
- **Root**: `GET /`
- **Users API**: `GET /api/v1/users`
- **Metrics**: `GET /metrics` (when enabled)

## Monitoring and Observability

### Prometheus Metrics
- HTTP request rates and latency
- Pod CPU and memory usage
- Application-specific metrics

### Grafana Dashboards
- Application performance overview
- Infrastructure monitoring
- Error rate and latency trends

### CloudWatch Integration
- Container logs: `/aws/eks/selar/containers`
- Application logs: `/aws/eks/selar/application`
- EKS cluster logs

### Alerting Rules
- High error rates (>10%)
- High latency (>1s 95th percentile)
- Pod crash loops
- Low replica counts

## Security Features

### Network Security
- VPC with private/public subnets
- Security groups with minimal required access
- Network policies for pod-to-pod communication
- Ingress controller with TLS termination

### Access Control
- AWS IAM roles for service accounts
- Kubernetes RBAC
- ECR repository policies
- Service account isolation

### Container Security
- Minimal base images
- Health checks and probes
- Resource limits and requests
- Non-root container execution

## Incident Response

Refer to [Incident Response Plan](deploy/observability/incident-response.md) for detailed procedures.

### Quick Troubleshooting


# Check pod status
kubectl get pods -n prod -l app=selar-sample-api

# View logs
kubectl logs -n prod -l app=selar-sample-api --tail=100

# Check service endpoints
kubectl get endpoints -n prod

# Scale deployment
kubectl scale deployment selar-sample-api -n prod --replicas=3

# Rollback deployment
helm rollback selar-sample-api -n prod
```

## Development Workflow

### Local Development
1. Make code changes in `apps/sample-api/`
2. Test locally with Docker
3. Deploy to local Kubernetes cluster
4. Verify functionality

### Production Deployment
1. Create feature branch
2. Open pull request (triggers CI pipeline)
3. Merge to main (triggers deployment pipeline)
4. Monitor deployment and application health

## Environment Configuration

### Local Environment Variables

export ENVIRONMENT=local
export PORT=8000
```

### Production Environment Variables

export ENVIRONMENT=prod
export PORT=8000
export LOG_LEVEL=info
```

## Cleanup

### Local Cleanup

# Destroy local deployment
cd modules/local-k8s
terraform destroy -auto-approve

# Stop Minikube
minikube stop
minikube delete

# Delete Kind cluster
kind delete cluster --name selar-local
```

### AWS Cleanup

# Remove Kubernetes resources
helm uninstall selar-sample-api -n prod
kubectl delete namespace prod

# Destroy AWS infrastructure
cd infra
terraform destroy -var-file="envs/prod/terraform.tfvars"
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

## Support

For questions or issues:
- Create an issue in the repository
- Review the [architecture documentation](diagrams/architecture.md)
- Check the [incident response guide](deploy/observability/incident-response.md)

## License

This project is created for the Selar DevOps assessment.