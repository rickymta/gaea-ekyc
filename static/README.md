# Gaea eKYC System - API Documentation

## Overview
The Gaea eKYC system provides comprehensive electronic Know Your Customer verification for Vietnamese Citizen Identity Cards (CCCD) using advanced security and AI technologies.

## Features

### 🔒 Digital Signature Verification
- PKI certificate validation
- ICAO LDS digital signature verification
- Government certificate authority validation

### 🎯 Data Extraction
- NFC chip data reading
- ASN.1 structure parsing
- Citizen information extraction

### 🤖 AI-Powered Biometric Matching
- InsightFace deep learning models
- Face matching between chip photo and selfie
- Anti-spoofing detection

### 🏛️ Government Integration
- Real-time validation with official databases
- Cross-verification of citizen information
- Compliance with Vietnamese regulations

## API Endpoints

### KYC Verification
- `POST /api/v1/verify` - Main verification endpoint
- `GET /api/v1/status/{verification_id}` - Check verification status

### Health & Monitoring
- `GET /health` - Basic health check
- `GET /health/detailed` - Comprehensive system status
- `GET /health/live` - Kubernetes liveness probe
- `GET /health/ready` - Kubernetes readiness probe

### Demo & Examples
- `GET /demo/sample-request` - Sample verification request
- `GET /demo/curl-examples` - Ready-to-use cURL commands

## Authentication
All API endpoints require Bearer token authentication:
```
Authorization: Bearer <your-jwt-token>
```

## Rate Limiting
- 60 requests per minute per IP address
- 429 status code returned when limit exceeded

## Error Handling
All errors follow RFC 7807 Problem Details format:
```json
{
  "error": "ValidationError",
  "message": "Invalid chip data format",
  "correlation_id": "uuid-v4",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Security Features
- CORS protection
- Security headers (HSTS, CSP, etc.)
- Rate limiting
- Request correlation tracking
- Comprehensive audit logging

## Getting Started

1. Obtain API credentials
2. Generate JWT token
3. Make verification request with CCCD chip data
4. Process verification results

For detailed examples, visit `/demo/curl-examples` endpoint.

## Support
For technical support and integration assistance, contact the development team.
