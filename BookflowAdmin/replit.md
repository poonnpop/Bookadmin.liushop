# Overview

A comprehensive back-office web application for managing an online bookstore's fulfillment operations. The system handles the complete order lifecycle from payment confirmation to shipping, with features for inventory management, shipping label generation, tracking number management, and business reporting. Built with Flask and designed to streamline daily fulfillment workflows for bookstore operations.

# User Preferences

Preferred communication style: Simple, everyday language.
Authentication: Temporarily disabled for development - all system features accessible without login (requested August 17, 2025).
Customer data entry: Single text box for copy-paste functionality instead of individual form fields (requested August 17, 2025).
Inventory management: CSV import/export functionality required for all inventory operations (requested August 17, 2025).

# System Architecture

## Web Framework and Structure
- **Flask-based MVC architecture** with blueprint organization for modular feature separation
- **Blueprints**: auth, orders, inventory, shipping, reports - each handling distinct business domains
- **Template inheritance** using Jinja2 with a base template for consistent UI/UX
- **Static assets** organized with CSS and JavaScript for frontend functionality

## Database Layer
- **SQLAlchemy ORM** with declarative base for database abstraction
- **Flexible database support** via DATABASE_URL environment variable (defaults to SQLite for development)
- **Connection pooling** configured with pool_recycle and pool_pre_ping for reliability
- **Model relationships** between Users, Customers, Products, Orders, and audit logs

## Authentication and Security
- **Flask-Login** for session management and user authentication
- **Werkzeug password hashing** for secure credential storage
- **Role-based access control** (admin/staff roles) for feature permissions
- **Session secret** configurable via environment variables

## Core Business Models
- **User management** with role-based permissions
- **Product catalog** with SKU tracking, stock quantities, and low-stock thresholds
- **Order processing** with status tracking (pending, confirmed, shipped, delivered)
- **Customer data** with address management for shipping
- **Audit logging** for tracking all system changes and actions

## Frontend Technology Stack
- **Bootstrap 5** with dark theme for responsive UI design
- **DataTables** for advanced table functionality with search and pagination
- **Chart.js** for dashboard analytics and reporting visualizations
- **Font Awesome** for consistent iconography across the interface

## PDF Generation and Printing
- **ReportLab library** for generating shipping labels as PDF documents
- **Barcode generation** capability for tracking numbers on labels
- **Print-optimized layouts** with configurable labels per page (6-8 labels per A4)

## Business Logic Organization
- **Inventory management** with automatic stock deduction and reservation tracking
- **Order workflow** from payment confirmation through shipping completion
- **Shipping integration** with address export and label generation capabilities
- **Reporting dashboard** with real-time metrics and historical data analysis

## Data Import/Export Capabilities
- **CSV/Excel support** for bulk operations like tracking number imports
- **Inventory CSV import/export** for bulk product management with automatic parsing
- **Address export** functionality for shipping provider integration
- **Customer data parsing** from single text field with automatic email/phone extraction
- **Pandas integration** for data processing and manipulation

# External Dependencies

## Core Framework Dependencies
- **Flask** - Web application framework
- **SQLAlchemy** - Database ORM and abstraction layer
- **Flask-Login** - User session management and authentication

## Frontend Libraries (CDN-hosted)
- **Bootstrap 5** - UI framework with dark theme support
- **DataTables** - Enhanced table functionality with search/pagination
- **Chart.js** - Dashboard charts and data visualization
- **Font Awesome** - Icon library for UI elements
- **jQuery** - JavaScript utility library for DOM manipulation

## PDF and Document Processing
- **ReportLab** - PDF generation for shipping labels
- **Pandas** - Data manipulation for import/export operations
- **Python Barcode** - Barcode generation for shipping labels

## Security and Utilities
- **Werkzeug** - WSGI utilities and security functions including password hashing
- **ProxyFix** - Middleware for handling proxy headers in deployment

## Database Support
- **SQLite** - Default development database
- **PostgreSQL support** - Via configurable DATABASE_URL for production deployments

## Development and Deployment
- **Python logging** - Configured for debugging and monitoring
- **Environment variable configuration** - For secrets and deployment settings
- **WSGI-compatible** - Ready for deployment with various WSGI servers