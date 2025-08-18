# Screenshot API

A powerful FastAPI-based screenshot service that captures high-quality screenshots of websites with extensive customization options.

## Features

- **Multiple Output Formats**: PNG, JPEG, and PDF support with quality controls
- **High-Quality PDF Generation**: Enhanced PDF output with custom scaling and dimensions
- **Customizable Viewports**: Desktop, mobile, and tablet viewports
- **Full-Page Capture**: Option to capture entire scrollable pages
- **Ad Blocking**: Built-in ad and popup blocking
- **Custom CSS Injection**: Modify page appearance before capture
- **Authentication Support**: HTTP Basic Authentication for protected sites
- **Delay Control**: Wait for dynamic content to load
- **Custom User Agents**: Specify custom user agent strings
- **Resource Loading**: Enhanced waiting for fonts and images to load completely

## Quick Start

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
python -m playwright install chromium
```

3. Run the server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Docker

1. Build the image:
```bash
docker build -t screenshot-api .
```

2. Run the container:
```bash
docker run -p 8000:8000 screenshot-api
```

## API Endpoints

### POST /screenshot

Capture a screenshot with full customization options.

**Request Body:**
```json
{
  "url": "https://example.com",
  "format": "png",
  "width": 1920,
  "height": 1080,
  "full_page": false,
  "delay": 1000,
  "viewport": "desktop",
  "custom_css": ".ads { display: none; }",
  "block_ads": true,
  "user_agent": "Custom User Agent",
  "username": "user",
  "password": "pass",
  "pdf_scale": 1.0
}
```

### GET /screenshot

Simple screenshot capture using query parameters.

**Example:**
```
GET /screenshot?url=https://example.com&format=png&width=1200&height=800&full_page=true
```

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | string | required | URL to capture |
| `format` | string | "png" | Output format (png, jpeg, pdf) |
| `width` | integer | 1920 | Viewport width in pixels |
| `height` | integer | 1080 | Viewport height in pixels |
| `full_page` | boolean | false | Capture entire scrollable page |
| `delay` | integer | 0 | Delay in milliseconds before capture |
| `viewport` | string | "desktop" | Device viewport (desktop, mobile, tablet) |
| `custom_css` | string | null | CSS to inject before capture |
| `block_ads` | boolean | false | Block common ads and popups |
| `user_agent` | string | null | Custom user agent string |
| `username` | string | null | Basic auth username |
| `password` | string | null | Basic auth password |
| `pdf_scale` | float | 1.0 | PDF scale factor (0.1 to 2.0) for quality control |

## Viewport Presets

- **Desktop**: 1920x1080
- **Mobile**: 375x667 (iPhone-like)
- **Tablet**: 768x1024 (iPad-like)

## PDF Quality Settings

For PDF output, the API provides enhanced quality controls:

- **Custom Dimensions**: PDFs respect width/height parameters instead of defaulting to A4
- **Scale Factor**: Use `pdf_scale` (0.1-2.0) to control output quality
  - `1.0`: Standard quality (default)
  - `1.5`: High quality (larger file size)
  - `0.8`: Compact quality (smaller file size)
- **Enhanced Loading**: Automatic waiting for fonts and images to load completely
- **Print Optimization**: Background graphics and CSS print styles are preserved

## Authentication

The API supports HTTP Basic Authentication for accessing protected websites:

```json
{
  "url": "https://protected-site.com/admin",
  "username": "admin",
  "password": "secret123",
  "format": "png"
}
```

**Use Cases:**
- Corporate intranets requiring login
- Development/staging environments with basic auth
- Protected APIs or admin panels
- Private documentation sites

**Security Notes:**
- Credentials are only used for the screenshot request
- Not stored or logged by the API
- Use HTTPS URLs when possible to protect credentials

## Error Handling

The API returns appropriate HTTP status codes:

- `200`: Success
- `400`: Bad Request (invalid parameters)
- `404`: URL not reachable
- `500`: Internal server error

## Rate Limiting

For production deployment, consider implementing rate limiting to prevent abuse.

## License

MIT License

