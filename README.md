# ShopFlow

ShopFlow is a microservices-based e-commerce backend that I built as my flagship cloud and DevOps engineering project. ShopFlow is the project where everything I have been learning came together. 

## Why ShopFlow and What It Does

I built ShopFlow because I wanted to manage multiple services, handle inter-service communication, provision cloud infrastrycture as code, and keep everything observable and continously delivered. 

The application is a simple e-commerce order system. A user can place an order through a frontend interface. That order gets process by the Order Service, which then notifies the Notification Service that something happened. Every interaction is routed through an API Gateway. This whole thing runs on Kubernetes on AWS EKS. 

Here is what each piece does:

- **API Gateway** - the single entry point for all external traffic. Every request from the frontend or any client goes through the gateway first. It routes requests to the right service based on the URL path. `/api/orders` goes to the Order Service. `/api/notifications` goes to the Notification Service. Ultimately, the gateway just receives, routes, and returns. 

- **Order Service** - handles everything related to orders. It exposes endpoints to create an order, list all orders, get a specific order by ID, update an order satus, and delete an order. When an order is created or its status changes, the Order Service immediately calls the Notfication Service to log the event. It has its own PostgreSQL database and runs on port 8000.

- **Notification Service** - listens for order events and logs them. Every time the Order Service creates or updaes an order, it sends a notification record to this service. The Notification Service stores these records in its own separete PostgreSQL database. It exposes endpoints to list all notifications and retrieve a specific one. It runs on port 8001 and never calls any other service. 

I chose this architecture deliberately. Each service has its own data, its deployment lifecycle, and can fail independently without taking down the others. So, I have loose coupling and high cohesion. 

The reason I used each tool:

- **Kubernetes** - containers alone aren't always enough. Kubernetes manages restarts, scaling, scheduling, networking, and configuration injection. 
- **Helm** - having raw kubernetes manifests for the three services across multiple environment will get messy. I used Helm to define templates once and pass different values per service. 
- **Terraform** - I just wanted to avoid clickOps. I wrote the infrastructre as code so the entire environment can be created and destroyed with just one command. 
- **GitHub Actions** - every push to main automatically tests, builds, pushes, and deploys. 
- **Prometheus and Grafana** - I needed to see what I was managing (how my services were running, handling requests, and not silently failing).

## Tech Stack

- **Language:** Python 3.11
- **Framework:** FastAPI
- **Database:** PostgreSQL 15
- **Container Registry:** Docker Hub
- **Orchestration:** Kubernetes on AWS EKS
- **Package Manager:** Helm
- **Infrastructure as Code:** Terraform
- **CI/CD:** GitHub Actions
- **Ingress:** Nginx Ingress Controller
- **Monitoring:** Prometheus and Grafana
- **Cloud:** AWS (EKS, VPC, EC2, IAM)

## Challenges and How I solved Them

Building this project wasn't exactly smooth. Here are the real problems I hit and how I worked through them:

**EBS CSI Driver and Persistent Storage**
When I deployed PostgreSQL with PersistentVolumeClaims on EKS, the pods got stuck in Pending state. The EBS CSI driver was crashing because it lacked the IAM permissions it needed. The proper fix is IRSA (IAM Roles for Service Accounts), which lets Kubernetes pods assume AWS IAM roles without hardcoded credentials.

Rather than block the rest of the project on this, I switched to `emptyDir` for storage — ephemeral storage that lives on the node. Data does not survive pod restarts, but everything else works correctly. In production this would be non-negotiable to fix.

**Ingress Routing and Port Mismatch**
After installing the Nginx Ingress Controller, hitting the Ingress address returned a 502 Bad Gateway error. The issue was a mismatch between the port in my Ingress resource and the actual service port. Once I corrected the targetPort, the gateway became reachable and `/health` returned healthy immediately.

**EKS Access Entry Issues**
I had to pivot from old aws-auth method to the new EKS Access Entries API. It was a steep learning curve, but it made my cluster much more modern and secure.


## Infrastructure and Cost Management

I provisioned the entire AWS infrastructure using Terraform with two reusable modules. The VPC module handles public and private subnets across two availability zones, internet gateway, NAT gateways, and route tables. The EKS module handles the control plane, IAM roles, and a node group of two `t3.small` EC2 instances. 

I ran `terraform destroy` after verifying the deployment each session. The infrastructure can be fully recreated at any time with `terraform apply`. 

## Monitoring and Evidence

In the /evidence and /monitoring folders, you will find:

- **Grafana Dashboard:** Charts showing exactly how much CPU and RAM my ShopFlow pods were using at a 5k spike order request
- **ShopFlow UI:** Screenshot of the ShopFlow UI running live. 
- **k8s Pod Status:** Screenshot of my terminal showing all pods in a 1/1 Running state.
- **GitHub Actions Success:** Evidence of my GitHub Actions pipelines turning green. 

### Visual Evidence
![Grafana Dashboard](./evidence/grafana-spike.png)
![ShopFlow UI](./evidence/frontend-success.png)
![K8s Pods Status](./evidence/k8s-pods-running.png)
![GitHub Actions Success](./evidence/github-actions-success.png)

## What I Learnt

- **Helm is not optional at scale.** Managing raw YAML for three services across environments would get messy quickly. With Helm's templating, I define the pattern once and values drive everything else for me.

- **Kubernetes won't manage cloud permissions for you.** The The EBS CSI issue taught me that Kubernetes and AWS are two separate systems. Kubernetes knows how to schedule pods but doesn't know anything about AWS IAM unless you explicitly configure IRSA.

- **Ingress is the right way to expose services.** 

- **Ephemeral storage has its own consequences.** I know exactly why this is unacceptable in production and what the correct fix is. But knowing wht a shortcut is a shortcut matters more than pretending it doesn't exist. 

- **Observability is not optional.** Grafana showed me things I would never have known from just looking at pod status. Live dashboards are a different type of vibe in your system. 

## How to Run This Project

### Prerequisites

- AWS CLI configured with the right IAM permissions
- Terraform installed
- kubectl installed
- Helm installed
- Docker and a Docker Hub account

### 1. Clone the repo
```bash
git clone https://github.com/Kitancodes/shopflow.git
cd shopflow
```

### 2. Provision the infrastructure
```bash
cd terraform
terraform init
terraform apply
```

### 3. Connect kubectl to the cluster
```bash
aws eks update-kubeconfig --region us-east-1 --name shopflow-cluster
kubectl get nodes
```

### 4. Create the namespace
```bash
kubectl apply -f helm/namespace.yaml
```

### 5. Deploy all services with Helm
```bash
helm install orders helm/orders -n shopflow
helm install notifications helm/notifications -n shopflow
helm install gateway helm/gateway -n shopflow
```

### 6. Install Nginx Ingress Controller

### 7. Install Prometheus and Grafana

### 8. Access Grafana

### 9. Verify everything is running perfectly
```bash
kubectl get all -n shopflow
kubectl get all -n monitoring
```

### 10. Tear down when done
```bash
cd terraform
terraform destroy
```

## Important Notes on Secrets
The `secret.yaml` files in each Helm chart contain placeholder values. Before deploying, replace the base64 encoded placeholders with actual credentials. 

```bash
echo -n "your_db_user" | base64
echo -n "your_db_password" | base64
echo -n "your_db_name" | base64
```

You should never commit real credentials to version control.
