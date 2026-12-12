variable "app_port" {
  description = "Local host port for the Nginx gateway"
  type        = number
  default     = 8083
}

variable "api_image" {
  description = "Local Quotes API image"
  type        = string
  default     = "infraguard-week4-quotes-api:local"
}

variable "web_image" {
  description = "Local web application image"
  type        = string
  default     = "infraguard-week4-web:local"
}

variable "postgres_image" {
  description = "PostgreSQL image"
  type        = string
  default     = "postgres:18"
}

variable "nginx_image" {
  description = "Nginx gateway image"
  type        = string
  default     = "nginx:1.27-alpine"
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "infraguard"
}

variable "db_user" {
  description = "PostgreSQL application user"
  type        = string
  default     = "infraguard"
}

variable "db_password" {
  description = "Local PostgreSQL password"
  type        = string
  sensitive   = true
}
