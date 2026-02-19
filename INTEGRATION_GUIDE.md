# Siddha Healthcare Guidance Platform - Integration Guide

## Overview

This guide helps you integrate the new Siddha Healthcare features into your existing Medicine Tracker Flask application.

## Project Structure

```
medicine tracker/
├── app.py                    # Main Flask application (UPDATED)
├── routes/
│   ├── __init__.py           # Routes package
│   └── health_routes.py      # Health, Medicine & Map routes
├── data/
│   └── siddha_content.json   # All content data (Conditions, Medicines, Usage Guide)
├── templates/
│   ├── health/
│   │   ├── index.html       # Health conditions listing
│   │   ├── condition.html   # Individual condition details
│   │   └── how_to_use.html  # Medicine usage guide
│   ├── medicine/
│   │   ├── index.html       # Medicine encyclopedia listing
│   │   └── detail.html      # Individual medicine details
│   └── maps/
│       ├── hospitals.html    # Nearby Siddha hospitals
│       └── medical_shops.html # Nearby medical shops
└── (existing files)
```

## What's Been Implemented

### Task 1: Health Solution System ✅
- Created 8 condition pages: Acne, Skin Diseases, Hair Fall, Body Heat, Ulcer, Diabetes, Joint Pain, PCOS
- Each condition includes: description, causes, foods to eat/avoid, medicines, home remedies, lifestyle practices
- Route: `/health/<condition_id>` (e.g., `/health/acne`)

### Task 2: Medicine Encyclopedia ✅
- Created detailed medicine pages with full transparency
- 8 medicines included: Triphala, Ashwagandha, Neem, Turmeric, Amla, Bhringraj, Shatavari, Ginger
- Route: `/medicine/<medicine_id>` (e.g., `/medicine/triphala`)

### Task 3: Medicine Usage Guide ✅
- Before/after food timing
- Mixing methods (milk, honey, water, ghee)
- Precautions
- Storage methods
- Duration usage
- Route: `/health/how-to-use`

### Task 4: Nearby Siddha Hospitals ✅
- Real-time geolocation
- Google Maps Places API integration
- Search for "Siddha Hospital"
- Route: `/maps/hospitals`

### Task 5: Nearby Medical Shops ✅
- Real-time geolocation
- Search for pharmacy/medical store
- Route: `/maps/medical-shops`

## Setup Requirements

### 1. Google Maps API Key (For Maps)

To enable the map features, you need a Google Maps API key:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the following APIs:
   - Maps JavaScript API
   - Places API
   - Geolocation API
4. Create API credentials (API key)
5. Replace `YOUR_API_KEY` in the HTML files:
   - `templates/maps/hospitals.html` (line ~350)
   - `templates/maps/medical_shops.html` (line ~350)

### 2. Start the Application

```bash
# Run the Flask application
python app.py
```

The application will be available at: `http://127.0.0.1:8000`

### 3. Access the New Features

Navigate to:
- Health Conditions: `/health`
- Individual condition: `/health/acne`
- Medicine Encyclopedia: `/medicine`
- Individual medicine: `/medicine/triphala`
- Usage Guide: `/health/how-to-use`
- Nearby Hospitals: `/maps/hospitals`
- Nearby Medical Shops: `/maps/medical-shops`

## API Endpoints

- `GET /health/api/conditions` - List all conditions
- `GET /health/api/condition/<id>` - Get specific condition
- `GET /medicine/api/all` - List all medicines
- `GET /medicine/api/<id>` - Get specific medicine
- `GET /health/api/how-to-use` - Get usage guide

## Configuration

### Environment Variables

Create a `.env` file if not already present:

```env
# Twilio Configuration (existing)
ACCOUNT_SID=your_twilio_account_sid
AUTH_TOKEN=your_twilio_auth_token

# Google Maps API (optional - for map features)
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
```

## Data Structure

The `data/siddha_content.json` file contains:

```json
{
  "conditions": [...],
  "medicines": [...],
  "medicine_usage_guide": {...}
}
```

You can add more conditions or medicines by editing this JSON file. The system will automatically render them.

## Troubleshooting

### Templates Not Loading
- Ensure the `templates` folder is in the correct location
- Check that Flask is using the correct template folder path

### Maps Not Working
- Verify Google Maps API key is valid
- Check browser console for errors
- Ensure `navigator.geolocation` is supported and permitted

### JSON Data Not Loading
- Check that `data/siddha_content.json` exists and is valid JSON
- Verify file path in `routes/health_routes.py`

### Blueprint Errors
- Ensure `routes/__init__.py` exists
- Verify blueprints are registered in `app.py`

## Maintaining Compatibility

The integration maintains backward compatibility with:
- ✅ Existing WhatsApp order system (Twilio)
- ✅ Medicine reminder scheduler
- ✅ Admin dashboard
- ✅ Existing HTML pages

## Adding New Content

To add new conditions or medicines, simply edit `data/siddha_content.json`:

```json
{
  "conditions": [
    {
      "id": "new-condition",
      "name": "New Condition",
      "description": "...",
      "causes": [...],
      "foods_to_eat": [...],
      "foods_to_avoid": [...],
      "medicines": [...],
      "home_remedies": [...],
      "lifestyle": [...]
    }
  ]
}
```

The new content will automatically appear in the system.

## Support

For issues or questions, refer to:
- Flask documentation: https://flask.palletsprojects.com/
- Google Maps Platform: https://developers.google.com/maps/documentation
- Siddha Medicine: Traditional Tamil healthcare system
