# AlphaDog Styles / Flipping Magic LLC - Buyer data handling policy

Applies to buyer personal data received from Amazon (name, shipping address, phone) via SP-API.

- **Purpose:** used only to fulfil that order (sent to the print-on-demand printer for delivery) and to confirm shipment with tracking. Never sold, shared for marketing, or used for any other purpose.
- **Recipients:** only the printer that ships the order (Printify). No other third parties.
- **Storage:** stored in the store's managed PostgreSQL database (DigitalOcean), encrypted at rest (AES-256) and in transit (TLS). Cloudflare Workers and GitHub Actions only pass data in memory; buyer data is never written to the repository or logs.
- **Access:** database and API reachable only with secret credentials held by the owner and the automated fulfilment job (GitHub encrypted secrets). No other users have access.
- **Retention:** address and phone are erased automatically 25 days after the order ships (job: /api/internal/market/purge, run by the fulfilment workflow). Order id, items and tracking remain.
- **Credentials:** kept only in encrypted secrets, never in code, logs or public repositories.
- **Incidents:** any suspected incident is investigated immediately, credentials rotated, and Amazon notified within 24 hours.
- **Review:** this policy is reviewed every 6 months.
