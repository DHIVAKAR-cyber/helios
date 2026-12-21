#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TF_DIR="$PROJECT_ROOT/infrastructure/terraform"

echo "================================="
echo "HELIOS Infrastructure Validation"
echo "================================="

echo "Checking Terraform installation"

command -v terraform
terraform version

echo "Checking infrastructure directory"

if [[ ! -d "$TF_DIR" ]]; then
    echo "ERROR: Terraform directory missing"
    exit 1
fi

if [[ ! -f "$TF_DIR/.terraform.lock.hcl" ]]; then
    echo "ERROR: Terraform lock file missing"
    exit 1
fi

echo "Checking Terraform formatting"

terraform -chdir="$TF_DIR" fmt \
    -check \
    -recursive \
    -diff

echo "Initializing Terraform"

terraform -chdir="$TF_DIR" init \
    -backend=false \
    -input=false \
    -lockfile=readonly \
    -no-color

echo "Validating Terraform configuration"

terraform -chdir="$TF_DIR" validate \
    -no-color

echo "Terraform validation successful"
