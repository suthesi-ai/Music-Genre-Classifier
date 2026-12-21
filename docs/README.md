# GitHub Pages showcase

The static dashboard is in this directory. In the repository's GitHub Pages settings, publish from the `main` branch and select the `/docs` folder. The site uses only relative asset paths and does not include the Flask source, trained model, or dataset.

To connect real predictions later, deploy the Flask app separately, set `API_ENDPOINT` at the top of `assets/dashboard.js` to its prediction route, and configure the API to allow requests from the Pages origin. The API should accept a multipart field named `audio` and return the Flask app's `prediction` and `top_genres` JSON fields. Leave `API_ENDPOINT` empty to keep the showcase in preview-only mode.
