terraform {
  backend "s3" {
    bucket         = "selar-terraform-state"    # replace with your bucket name
    key            = "eks/terraform.tfstate"
    region         = "us-west-2"
    dynamodb_table = "selar-terraform-lock"
    encrypt        = true
  }
}
