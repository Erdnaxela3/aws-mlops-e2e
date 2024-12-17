module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 18.31.2"

  cluster_name                    = var.project_name
  cluster_version                 = "1.31"
  cluster_endpoint_private_access = true
  cluster_endpoint_public_access  = true

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  eks_managed_node_group_defaults = {
    ami_type  = "AL2_x86_64"
    disk_size = 50
  }

  eks_managed_node_groups = {
    node_group = {
      min_size     = 1
      max_size     = 3
      desired_size = 2

      instance_types = ["c5.xlarge"]
      capacity_type  = "ON_DEMAND"

      update_config = {
        max_unavailable_percentage = 50
      }
    }
  }

  # self_managed_node_group_defaults = {
  #   root_volume_type = "gp2"
  #   root_volume_size = 20
  # }

  # self_managed_node_groups = {
  #   worker_group_1 = {
  #     name                          = "worker-group-1"
  #     instance_type                 = "t2.small"
  #     min_size                      = 1
  #     max_size                      = 3
  #     desired_capacity              = 2
  #     additional_security_group_ids = [aws_security_group.worker_group_mgmt_one.id]
  #   }
  # }
}

data "aws_eks_cluster" "cluster" {
  name = module.eks.cluster_id
}

data "aws_eks_cluster_auth" "cluster" {
  name = module.eks.cluster_id
}
