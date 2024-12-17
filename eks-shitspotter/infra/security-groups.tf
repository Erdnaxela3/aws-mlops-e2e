
resource "aws_security_group" "worker_group_mgmt_one" {
  name_prefix = "worker_group_mgmt_one"
  vpc_id      = module.vpc.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "worker_group_mgmt_one" {
  security_group_id = aws_security_group.worker_group_mgmt_one.id

  cidr_ipv4   = "10.0.0.0/8"
  ip_protocol = "tcp"
  from_port   = 22
  to_port     = 22
}

resource "aws_security_group" "worker_group_mgmt_two" {
  name_prefix = "worker_group_mgmt_two"
  vpc_id      = module.vpc.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "worker_group_mgmt_two" {
  security_group_id = aws_security_group.worker_group_mgmt_two.id

  cidr_ipv4   = "192.168.0.0/16"
  ip_protocol = "tcp"
  from_port   = 22
  to_port     = 22
}

resource "aws_security_group" "all_worker_mgmt" {
  name_prefix = "all_worker_management"
  vpc_id      = module.vpc.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "all_worker_mgmt" {
  for_each = toset(["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"])
  
  security_group_id = aws_security_group.all_worker_mgmt.id
  cidr_ipv4 = each.value
  ip_protocol = "tcp"
  from_port   = 22
  to_port     = 22
}
