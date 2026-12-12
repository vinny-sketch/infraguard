resource "docker_image" "postgres" {
  name         = var.postgres_image
  keep_locally = true
}

resource "docker_image" "nginx" {
  name         = var.nginx_image
  keep_locally = true
}

resource "docker_container" "postgres" {
  name  = "infraguard-week4-postgres"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}"
  ]

  restart = "unless-stopped"

  volumes {
    volume_name    = docker_volume.postgres_data.name
    container_path = "/var/lib/postgresql"
  }

  healthcheck {
    test         = ["CMD-SHELL", "pg_isready -U ${var.db_user} -d ${var.db_name}"]
    interval     = "5s"
    timeout      = "3s"
    retries      = 10
    start_period = "10s"
  }

  networks_advanced {
    name = docker_network.infraguard.name
  }
}

resource "docker_container" "quotes_api" {
  name  = "infraguard-week4-quotes-api"
  image = docker_image.quotes_api.image_id

  env = [
    "DATABASE_URL=postgresql://${var.db_user}:${var.db_password}@infraguard-week4-postgres:5432/${var.db_name}"
  ]

  restart = "unless-stopped"

  depends_on = [
    docker_container.postgres
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["quotes-api"]
  }
}

resource "docker_container" "web" {
  name  = "infraguard-week4-web"
  image = docker_image.web.image_id

  env = [
    "QUOTES_API_BASE_URL=http://infraguard-week4-quotes-api:5000"
  ]

  restart = "unless-stopped"

  depends_on = [
    docker_container.quotes_api
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["web"]
  }
}

resource "docker_container" "nginx" {
  name  = "infraguard-week4-nginx"
  image = docker_image.nginx.image_id

  restart = "unless-stopped"

  ports {
    internal = 80
    external = var.app_port
    ip       = "127.0.0.1"
  }

  volumes {
    host_path      = abspath("${path.module}/../nginx/nginx.conf")
    container_path = "/etc/nginx/conf.d/default.conf"
    read_only      = true
  }

  depends_on = [
    docker_container.quotes_api,
    docker_container.web
  ]

  networks_advanced {
    name = docker_network.infraguard.name
  }
}

output "app_url" {
  description = "Local URL for the InfraGuard application"
  value       = "http://localhost:${var.app_port}"
}

