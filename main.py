from fastapi import FastAPI, HTTPException, Query, Form
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from playwright.async_api import async_playwright
import asyncio
import base64
import io
from typing import Optional, Literal
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Screenshot API",
    description="A powerful screenshot API for capturing website screenshots with various customization options",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScreenshotRequest(BaseModel):
    url: HttpUrl
    format: Literal["png", "jpeg", "pdf"] = "png"
    width: int = 1920
    height: int = 1080
    full_page: bool = False
    delay: int = 0
    viewport: Literal["desktop", "mobile", "tablet"] = "desktop"
    custom_css: Optional[str] = None
    block_ads: bool = False
    user_agent: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    pdf_scale: float = 1.0  # PDF scale factor (0.1 to 2.0)

# Viewport configurations
VIEWPORT_CONFIGS = {
    "desktop": {"width": 1920, "height": 1080},
    "mobile": {"width": 375, "height": 667},
    "tablet": {"width": 768, "height": 1024}
}

# Common ad-blocking CSS
AD_BLOCKING_CSS = """
/* Common ad selectors */
.ad, .ads, .advertisement, .banner-ad, .google-ad,
[class*="ad-"], [class*="ads-"], [id*="ad-"], [id*="ads-"],
.adsystem, .adsbygoogle, .adnxs, .doubleclick,
iframe[src*="googlesyndication"], iframe[src*="doubleclick"],
iframe[src*="googleadservices"], iframe[src*="amazon-adsystem"] {
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
    height: 0 !important;
    width: 0 !important;
}

/* Pop-up and overlay blocking */
.popup, .modal, .overlay, .lightbox,
[class*="popup"], [class*="modal"], [class*="overlay"] {
    display: none !important;
}

/* Cookie banners and notifications */
.cookie-banner, .cookie-notice, .gdpr-banner,
[class*="cookie"], [class*="gdpr"], [class*="consent"] {
    display: none !important;
}
"""

async def capture_screenshot(request: ScreenshotRequest) -> bytes:
    """Capture screenshot using Playwright"""
    try:
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-gpu',
                    '--no-first-run',
                    '--no-default-browser-check',
                    '--disable-default-apps'
                ]
            )
            
            # Create context with viewport settings
            viewport_config = VIEWPORT_CONFIGS.get(request.viewport, VIEWPORT_CONFIGS["desktop"])
            if request.width and request.height:
                viewport_config = {"width": request.width, "height": request.height}
            
            context_options = {
                "viewport": viewport_config,
                "ignore_https_errors": True,
            }
            
            if request.user_agent:
                context_options["user_agent"] = request.user_agent
            
            # Set up HTTP credentials if provided
            if request.username and request.password:
                context_options["http_credentials"] = {
                    "username": request.username,
                    "password": request.password
                }
            
            context = await browser.new_context(**context_options)
            
            page = await context.new_page()
            
            # Navigate to the URL
            try:
                await page.goto(str(request.url), wait_until="networkidle", timeout=30000)
            except Exception as e:
                logger.error(f"Failed to navigate to {request.url}: {str(e)}")
                raise HTTPException(status_code=404, detail=f"Could not reach URL: {str(e)}")
            
            # Apply custom CSS if provided
            css_to_inject = ""
            if request.block_ads:
                css_to_inject += AD_BLOCKING_CSS
            if request.custom_css:
                css_to_inject += request.custom_css
            
            if css_to_inject:
                await page.add_style_tag(content=css_to_inject)
            
            # Wait for specified delay
            if request.delay > 0:
                await asyncio.sleep(request.delay / 1000)  # Convert ms to seconds
            
            # Take screenshot
            screenshot_options = {
                "type": request.format if request.format != "pdf" else "png",
                "full_page": request.full_page,
            }
            
            if request.format == "pdf":
                # Wait for all resources to load completely
                await page.wait_for_load_state("networkidle")
                await page.wait_for_timeout(1000)  # Additional wait for fonts/images
                
                # For PDF, use page.pdf() with high-quality settings
                pdf_options = {
                    "print_background": True,
                    "prefer_css_page_size": True,
                    "margin": {"top": "0.5cm", "right": "0.5cm", "bottom": "0.5cm", "left": "0.5cm"},
                    "scale": max(0.1, min(2.0, request.pdf_scale)),  # Clamp scale between 0.1 and 2.0
                }
                
                # Use custom dimensions if specified, otherwise use A4
                if request.width and request.height:
                    # Convert pixels to inches (assuming 96 DPI)
                    width_inches = request.width / 96
                    height_inches = request.height / 96
                    pdf_options["width"] = f"{width_inches}in"
                    pdf_options["height"] = f"{height_inches}in"
                else:
                    pdf_options["format"] = "A4"
                
                pdf_bytes = await page.pdf(**pdf_options)
                await browser.close()
                return pdf_bytes
            else:
                screenshot_bytes = await page.screenshot(**screenshot_options)
                await browser.close()
                return screenshot_bytes
                
    except Exception as e:
        logger.error(f"Screenshot capture failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Screenshot capture failed: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Screenshot API",
        "version": "1.0.0",
        "endpoints": {
            "screenshot": "/screenshot",
            "docs": "/docs",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "screenshot-api"}

@app.post("/screenshot")
async def take_screenshot(request: ScreenshotRequest):
    """Take a screenshot of the specified URL"""
    try:
        screenshot_bytes = await capture_screenshot(request)
        
        # Determine content type
        if request.format == "png":
            media_type = "image/png"
        elif request.format == "jpeg":
            media_type = "image/jpeg"
        elif request.format == "pdf":
            media_type = "application/pdf"
        else:
            media_type = "image/png"
        
        return Response(
            content=screenshot_bytes,
            media_type=media_type,
            headers={
                "Content-Disposition": f"inline; filename=screenshot.{request.format}",
                "Cache-Control": "no-cache"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/screenshot")
async def take_screenshot_get(
    url: str = Query(..., description="URL to capture"),
    format: Literal["png", "jpeg", "pdf"] = Query("png", description="Output format"),
    width: int = Query(1920, description="Viewport width"),
    height: int = Query(1080, description="Viewport height"),
    full_page: bool = Query(False, description="Capture full page"),
    delay: int = Query(0, description="Delay in milliseconds"),
    viewport: Literal["desktop", "mobile", "tablet"] = Query("desktop", description="Device viewport"),
    custom_css: Optional[str] = Query(None, description="Custom CSS to inject"),
    block_ads: bool = Query(False, description="Block ads and popups"),
    user_agent: Optional[str] = Query(None, description="Custom user agent"),
    username: Optional[str] = Query(None, description="Basic auth username"),
    password: Optional[str] = Query(None, description="Basic auth password"),
    pdf_scale: float = Query(1.0, description="PDF scale factor (0.1 to 2.0)")
):
    """Take a screenshot using GET method (for simple requests)"""
    request = ScreenshotRequest(
        url=url,
        format=format,
        width=width,
        height=height,
        full_page=full_page,
        delay=delay,
        viewport=viewport,
        custom_css=custom_css,
        block_ads=block_ads,
        user_agent=user_agent,
        username=username,
        password=password,
        pdf_scale=pdf_scale
    )
    
    return await take_screenshot(request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

