variable "stripe_secret_key" {
  type = string
  sensitive = true
  default = ""
  description = "Stripe secret key (set via FT_VAR_stripe_secret_key env var)"
}

variable "stripe_webhook_secret" {
  type = string
  sensitive = true
  default = ""
}

variable "admin_token" {
  type      = string
  sensitive = true
  default   = ""
  description = "Admin token for the shop admin UI (set via TF_VAR_admin_token env var)"
}