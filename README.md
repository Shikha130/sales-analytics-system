# Sales Analytics System

A Python-based sales analytics application that reads sales data, performs analysis, integrates with an external product API, enriches data, and generates a detailed sales report.

---

## Features
- Read and clean sales data with encoding handling
- Validate and optionally filter transactions
- Perform sales analysis (revenue, regions, trends, products)
- Fetch product data from external API
- Enrich sales records with API information
- Generate a professional sales report
- Error handling with user-friendly messages

---

## Project Structure
sales-analytics-system/
│
├── data/
│ ├── sales_data.txt
│ ├── enriched_sales_data.txt
│
├── output/
│ └── sales_report.txt
│
├── utils/
│ ├── file_handler.py
│ ├── data_processor.py
│ └── api_handler.py
│
├── main.py
├── requirements.txt
└── README.md
---

## Setup Instructions

### 1. Prerequisites
- Python 3.9 or above installed
- Internet connection (for API access)

### 2. Install Dependencies
Open terminal in the project root folder and run:

```bash
pip install -r requirements.txt
