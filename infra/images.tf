resource "docker_image" "quotes_api" {
  name         = var.api_image
  keep_locally = true

  build {
    context    = "${path.module}/../quotes-api"
    dockerfile = "Dockerfile"
  }
}

resource "docker_image" "web" {
  name         = var.web_image
  keep_locally = true

  build {
    context    = "${path.module}/../web"
    dockerfile = "Dockerfile"
  }
}

resource "docker_volume" "postgres_data" {
  name = "infraguard_terraform_week4_postgres_data"

  labels {
    label = "managed-by"
    value = "terraform"
  }

  labels {
    label = "project"
    value = "infraguard"
  }
}
