terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 3.0"
    }
  }
}

# Which Kubernetes to talk to: the one in Docker Desktop
provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = var.kube_context
}

# A separate space, so nothing mixes with the k8s/ files
resource "kubernetes_namespace_v1" "app" {
  metadata {
    name = "predictive-maintenance"
  }
}

# The rule: keep this many copies of the API running
resource "kubernetes_deployment_v1" "api" {
  metadata {
    name      = "api"
    namespace = kubernetes_namespace_v1.app.metadata[0].name
  }

  spec {
    replicas = var.replicas

    selector {
      match_labels = { app = "api" }
    }

    template {
      metadata {
        labels = { app = "api" }
      }

      spec {
        container {
          name  = "api"
          image = "ghcr.io/yutasatoru1-eng/predictive-maintenance-api:${var.image_tag}"

          port {
            container_port = 8000
          }

          readiness_probe {
            http_get {
              path = "/docs"
              port = 8000
            }
          }
        }
      }
    }
  }
}

# One stable address in front of the copies
resource "kubernetes_service_v1" "api" {
  metadata {
    name      = "api"
    namespace = kubernetes_namespace_v1.app.metadata[0].name
  }

  spec {
    selector = { app = "api" }

    port {
      port = 8000
    }
  }
}
