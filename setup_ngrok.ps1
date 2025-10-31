# Download and setup ngrok for Windows
$ngrokUrl = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"
$ngrokZip = "ngrok.zip"
$ngrokDir = "C:\ngrok"

Write-Host "Downloading ngrok..." -ForegroundColor Green

# Create directory
if (-Not (Test-Path $ngrokDir)) {
    New-Item -ItemType Directory -Path $ngrokDir | Out-Null
}

# Download ngrok
Invoke-WebRequest -Uri $ngrokUrl -OutFile $ngrokZip
Write-Host "Download complete!" -ForegroundColor Green

# Extract
Write-Host "Extracting ngrok..." -ForegroundColor Green
Expand-Archive -Path $ngrokZip -DestinationPath $ngrokDir -Force

# Clean up
Remove-Item $ngrokZip

Write-Host "ngrok installed successfully!" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Run: C:\ngrok\ngrok.exe http 8000" -ForegroundColor Yellow
Write-Host "2. Copy the HTTPS URL from ngrok output" -ForegroundColor Yellow
Write-Host "3. Go to Twilio Console > Messaging > WhatsApp Sandbox" -ForegroundColor Yellow
Write-Host "4. Set 'When a message comes in' to: https://your-ngrok-url/whatsapp-order" -ForegroundColor Yellow
