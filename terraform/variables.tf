variable "replicas" {
  description = "Number of API copies"
  type        = number
  default     = 2
}

variable "image_tag" {
  description = "Version of the API image, published by the CI/CD pipeline"
  type        = string
  default     = "362a79203bd9cedf75f502d8bbc15c8ec00b776d"
}

variable "kube_context" {
  description = "Kubernetes cluster to use"
  type        = string
  default     = "docker-desktop"
}
