# Whimsy Crafts

Family e-commerce platform. Handmade goods crafted by the family, sold online.

**Domain:** whimsy-crafts.com  
**Architecture:** Main landing page at root domain; each shop at its own subdomain.

---

## Directory Structure

```
whimsy-crafts/
│
├── README.md
│
├── terraform/
│   ├── shared/                       # provisioned once: Route53 hosted zone,
│   │   ├── main.tf                   # ACM wildcard cert (*.whimsy-crafts.com)
│   │   ├── variables.tf
│   │   └── outputs.tf
│   │
│   ├── modules/
│   │   └── shop/                     # reusable module — every new shop calls this
│   │       ├── main.tf               # S3 bucket + CloudFront distribution + Route53 record
│   │       ├── variables.tf
│   │       └── outputs.tf
│   │
│   ├── landing/                      # whimsy-crafts.com root site infra
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   │
│   └── knits/                        # knits.whimsy-crafts.com infra
│       ├── main.tf                   # calls the shop module + adds backend resources
│       ├── variables.tf
│       └── outputs.tf
│
├── landing/                          # React app — whimsy-crafts.com landing page
│   ├── public/
│   └── src/
│       └── components/
│
└── shops/
    └── knits/                        # knits.whimsy-crafts.com
        ├── frontend/                 # React app
        │   ├── public/
        │   └── src/
        │       └── components/
        └── backend/                  # Python API
            ├── src/
            │   └── app/
            └── tests/
```

---

## Notes

- **`terraform/shared/`** is the foundation — run this first, once. Everything else depends on it.
- **`terraform/modules/shop/`** is never applied directly — it's a reusable library called by `landing/`, `knits/`, and any future shops.
- **`shops/knits/backend/`** structure will expand once the Python API shape is decided (FastAPI / Flask / Lambda).
- Adding a new shop = new `terraform/<shopname>/` folder + new `shops/<shopname>/` folder.

## Shops

| Shop | URL | Status |
|------|-----|--------|
| Landing | whimsy-crafts.com | 🚧 in progress |
| Knits | knits.whimsy-crafts.com | 🚧 in progress |
