# EKS Shipspotter model deployment

This project is a simple example of how to deploy a pre-trained model docker image using Terraform and EKS.

## Architecture

<img src="docs/architecture.svg" width="75%">

## Features

- Terraform deployment
- EKS cluster
- Canary deployment, kubernetes deployment strategy
- Model versionning can be managed with the different image tags
- Horizontal scaling can be managed with the EKS cluster
- Custom domain

The model is serve using a simple FastAPI application on port 7026.

## Prerequisites

- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [Terraform](https://developer.hashicorp.com/terraform/tutorials/aws-get-started/install-cli)
- [Node.js](https://nodejs.org/en/download/package-manager)
- [kubectl](https://kubernetes.io/docs/tasks/tools/#kubectl)
- Modify the url in `eks-shitspotter/test/index.js` with your custom domain
- The image in the `eks-shitspotter/k8s-simple/deployment*` files, if you want to use your own image

## Setup

Setup test environment:
```bash
cd test
npm install
```

Setup the Terraform environment:
```bash
cd ../infra
terraform init
```

## Deployment


Deploy the resources:
```bash
terraform apply --auto-approve
```

Update the kubeconfig:
```bash
aws eks update-kubeconfig \
        --name $(terraform output -raw cluster_name) \
        --region $(terraform output -raw region)
```

Deploy the namespace, deployment, service and load balancer:
```bash
cd ../k8s-simple
kubectl apply -f namespace.yaml
kubectl apply --filename deployment-1-0-0.yaml
kubectl apply --filename load-balancer-1.yaml
```
2 replicas of version 1.0.0 are deployed.

Route to your custom domain:
- Get the load balancer `DNS name` at [link](https://eu-west-3.console.aws.amazon.com/ec2/home?region=eu-west-3#LoadBalancers)
- Update your DNS provider with your domain (e.g. `api.example.com`) and the load balancer DNS name as value

Test the deployment:
```bash
cd ../test
node .
```

## Canary deployment

To switch to version 2.0.0 of the model:
- We will scale down replicas of the older version and deploy some replicas of the new version.
- Update the load balancer to route the traffic to the new and old versions.
- Deploy more replicas of the new version to match the initial number of replicas.
- Update the load balancer to route all the traffic to the new version.
- Delete the old versions pods.

Scale up the old version and deploy the new version:
```bash
cd ../k8s-simple
kubectl scale --replicas=1 deployment poop-1-0-0 -n canary-simple
kubectl apply --filename deployment-2-0-0.yaml
kubectl apply --filename load-balancer-2.yaml
```
This will keep 1 replica of the old version and deploy 1 replica of the new version.

Test the deployment:
```bash
cd ../test
node .
```

Scale up the new version, update the load balancer and delete the old version:
```bash
cd ../k8s-simple
kubectl scale --replicas=2 deployment poop-2-0-0 -n canary-simple
kubectl apply --filename load-balancer-3.yaml
kubectl delete deployments poop-1-0-0 -n canary-simple
```
This will deploy 2 replicas of the new version and route all the traffic to the new version, all the old version pods will be deleted.

List all resources:
```bash
kubectl get all -n canary-simple
```

Remove all pods and the namespace:
```bash
kubectl delete deployments --all -n canary-simple
kubectl delete services --all -n canary-simple
kubectl delete namespaces canary-simple
```

## Locust load testing

To test the deployment with a load test, you can use the `locust` tool and the `locust_stress.py` provided in the `test` folder.

```bash
locust -f locust_stress.py --host=http://api.example.com
```

Then go to [http://localhost:8089/](http://localhost:8089/) and start the test.

## Cleanup

Destroy the resources:

```bash
cd ../infra
terraform destroy
```

- You might need to manually delete the load balancer at [link](https://eu-west-3.console.aws.amazon.com/ec2/home?region=eu-west-3#LoadBalancers) if the command gets stuck at deleting the `module.vpc.aws_internet_gateway.this[0]`
- Same thing for the VPC, it might get stuck at deleting the `module.vpc.aws_vpc.this[0]` so you can delete it manually at [link](https://eu-west-3.console.aws.amazon.com/vpcconsole/home?region=eu-west-3#vpcs:)