# ⚡ Stretch: the rented machine of Lab 1, declared as code instead of typed as commands.
# `terraform apply` makes the real world match this file; `terraform destroy` removes it all.

terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

# Point Terraform at Floci, the AWS simulator on this PC. For real AWS, delete everything
# in this block except the region, and log in with real keys.
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  endpoints {
    ec2 = "http://localhost:4566"
    sts = "http://localhost:4566"
  }
}

variable "machines" {
  description = "How many web servers to rent"
  default     = 1
}

variable "ami" {
  default = "ami-ubuntu2404-amd64" # Ubuntu 24.04 (on an Apple-silicon Mac: ami-ubuntu2404-arm64)
}

variable "type" {
  default = "t3.small" # 2 vCPU, 2 GiB (on an Apple-silicon Mac: t4g.small)
}

# The firewall: open the doors for SSH (22) and the web (80).
resource "aws_security_group" "web" {
  name        = "tf-web"
  description = "Lab 2 stretch: web server"
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# The machines themselves. UserData installs and starts nginx at first boot.
resource "aws_instance" "web" {
  count                  = var.machines
  ami                    = var.ami
  instance_type          = var.type
  key_name               = "lab1-key"
  vpc_security_group_ids = [aws_security_group.web.id]
  user_data              = <<-SCRIPT
    #!/bin/bash
    until command -v sshd >/dev/null; do sleep 2; done   # wait until the machine's own setup ends
    apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq nginx
    echo "<h1>Sabrina Carpenter Live in Nashville</h1><p>Web server ${count.index + 1}, built by Terraform</p>" > /var/www/html/index.html
    # Floci's metadata relay already uses port 80 (on 169.254.169.254), so nginx listens on the machine's own address
    sed -i "s/listen 80 default_server;/listen $(hostname -I | cut -d' ' -f1):80 default_server;/" /etc/nginx/sites-enabled/default
    service nginx start
  SCRIPT
  tags = { Name = "tf-web-${count.index + 1}" }
}

output "machines" {
  value = aws_instance.web[*].id
}
