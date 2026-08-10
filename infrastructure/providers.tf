provider "aws" {
  region  = "eu-west-3"
  profile = "terraform-dev"

  default_tags {
    tags = {
      Project     = "order-management-system"
      Environment = "dev"
      ManagedBy   = "terraform"
    }
  }
}