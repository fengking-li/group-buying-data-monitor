# Deployment Guide

This document provides the necessary steps to deploy the platform data scraper and notification system.

## Prerequisites

- Python 3.8+ is required.
- Install necessary Python libraries:
  ```bash
  pip install requests
  ```

## Steps to Deploy

1. Clone the repository to your local machine.

2. Configure the platform data scraper:
   - Edit `src/data_scraper/platform_data_scraper.py` to update the platform URL.
   - Set the desired interval for data fetching (default is 7200 seconds).

3. Configure Feishu notification:
   - Edit `src/notification/feishu_notification.py` and update the Feishu webhook URL.

4. Run the data scraper script:
   ```bash
   python src/data_scraper/platform_data_scraper.py
   ```

5. Verify the scraper is fetching and processing data as expected.

6. Notifications will be sent to Feishu upon completion.

## Troubleshooting

- If data is not fetched, verify the platform URL and ensure it is returning valid JSON data.
- If notifications are not sent, check the Feishu webhook URL and network connectivity.