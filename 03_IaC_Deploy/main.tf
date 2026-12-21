terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  description = "Region Cloud cible pour l'environnement staging"
  type        = string
  default     = "eu-west-3"
}

variable "project_name" {
  description = "Nom du projet DevSecOps"
  type        = string
  default     = "emsi-cloudnotes-staging"
}

resource "aws_vpc" "staging" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name    = "${var.project_name}-vpc"
    Project = "DevSecOps-EMSI-2026"
    Owner   = "Hosni-Lahouifi"
  }
}

resource "aws_subnet" "private_app" {
  vpc_id                  = aws_vpc.staging.id
  cidr_block              = "10.20.1.0/24"
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-private-subnet"
    Tier = "Application"
  }
}

resource "aws_security_group" "app_sg" {
  name        = "${var.project_name}-sg"
  description = "Flux stricts vers l'API CloudNotes (aucun SSH public)"
  vpc_id      = aws_vpc.staging.id

  ingress {
    description = "Trafic HTTPS interne depuis le VPC uniquement"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = [aws_vpc.staging.cidr_block]
  }

  egress {
    description = "Sortie HTTPS uniquement pour mises a jour securite"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-sg"
  }
}

resource "aws_s3_bucket" "artifacts" {
  bucket = "${var.project_name}-sbom-artifacts"

  tags = {
    Name    = "${var.project_name}-artifacts"
    Purpose = "SBOM-Reports-Audit"
  }
}

resource "aws_s3_bucket_public_access_block" "artifacts" {
  bucket                  = aws_s3_bucket.artifacts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
