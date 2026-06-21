terraform {
  required_version = ">= 1.8"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  backend "gcs" {
    bucket = "academicode-tf-state"
    prefix = "terraform/state"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# ── Cloud SQL (PostgreSQL 15) ──────────────────────────────────────────────
resource "google_sql_database_instance" "main" {
  name             = "academicode-db-${var.environment}"
  database_version = "POSTGRES_15"
  region           = var.region

  deletion_protection = var.environment == "production"

  settings {
    tier              = var.db_tier
    availability_type = var.environment == "production" ? "REGIONAL" : "ZONAL"
    disk_size         = 20
    disk_autoresize   = true

    backup_configuration {
      enabled                        = var.environment == "production"
      point_in_time_recovery_enabled = var.environment == "production"
    }

    ip_configuration {
      ipv4_enabled    = false
      private_network = google_compute_network.vpc.id
    }
  }
}

resource "google_sql_database" "academicode" {
  name     = "academicode"
  instance = google_sql_database_instance.main.name
}

resource "google_sql_user" "app" {
  name     = "academicode"
  instance = google_sql_database_instance.main.name
  password = var.db_password
}

# ── VPC ────────────────────────────────────────────────────────────────────
resource "google_compute_network" "vpc" {
  name                    = "academicode-vpc-${var.environment}"
  auto_create_subnetworks = false
}

resource "google_compute_global_address" "private_ip" {
  name          = "academicode-private-ip"
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  prefix_length = 16
  network       = google_compute_network.vpc.id
}

resource "google_service_networking_connection" "vpc_connection" {
  network                 = google_compute_network.vpc.id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_ip.name]
}

# ── Cloud Run — API ───────────────────────────────────────────────────────
resource "google_cloud_run_v2_service" "api" {
  name     = "academicode-api-${var.environment}"
  location = var.region

  template {
    scaling {
      min_instance_count = var.environment == "production" ? 1 : 0
      max_instance_count = 10
    }
    containers {
      image = var.api_image

      resources {
        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }

      env {
        name  = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.db_url.secret_id
            version = "latest"
          }
        }
      }
      env {
        name  = "JWT_SECRET_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.jwt_secret.secret_id
            version = "latest"
          }
        }
      }
      env {
        name  = "OPENAI_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.openai_key.secret_id
            version = "latest"
          }
        }
      }
    }

    vpc_access {
      network_interfaces {
        network    = google_compute_network.vpc.id
        subnetwork = google_compute_subnetwork.api.id
      }
      egress = "PRIVATE_RANGES_ONLY"
    }
  }

  depends_on = [google_service_networking_connection.vpc_connection]
}

# ── Cloud Run — Frontend ──────────────────────────────────────────────────
resource "google_cloud_run_v2_service" "frontend" {
  name     = "academicode-frontend-${var.environment}"
  location = var.region

  template {
    scaling {
      min_instance_count = 0
      max_instance_count = 5
    }
    containers {
      image = var.frontend_image
      resources {
        limits = {
          cpu    = "0.5"
          memory = "256Mi"
        }
      }
    }
  }
}

# Public access for frontend
resource "google_cloud_run_v2_service_iam_member" "frontend_public" {
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.frontend.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# ── Subnetwork ────────────────────────────────────────────────────────────
resource "google_compute_subnetwork" "api" {
  name          = "academicode-api-subnet"
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
  network       = google_compute_network.vpc.id
}

# ── Secret Manager ────────────────────────────────────────────────────────
resource "google_secret_manager_secret" "db_url" {
  secret_id = "academicode-db-url-${var.environment}"
  replication { auto {} }
}

resource "google_secret_manager_secret" "jwt_secret" {
  secret_id = "academicode-jwt-secret-${var.environment}"
  replication { auto {} }
}

resource "google_secret_manager_secret" "openai_key" {
  secret_id = "academicode-openai-key-${var.environment}"
  replication { auto {} }
}
