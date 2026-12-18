Automated Currency Exchange Rate Data Acquisition, Preprocessing and Storage

1. Project Overview

This project develops a Python-based system to retrieve currency exchange rates from an online JSON API, clean and process the collected data, and store historical exchange rates in a SQLite database.

The system uses EUR as the base currency and focuses on five target currencies: USD, GBP, INR, CAD and AUD.

2. Project Objectives

Retrieve exchange rates from ExchangeRate-API.

Extract and preprocess JSON data using Python and Pandas.

Remove duplicates and handle missing or invalid values.

Store exchange rate records in SQLite.

Maintain historical currency data in CSV format.

Calculate daily percentage changes and moving averages.

Automate data collection using GitHub Actions.

Test individual functions and the integration between the user interface and the database.

3. Technologies Used

Technology	
Python	Programming language,
Pandas	Data processing and cleaning,
JSON	Data source,
SQLite	Database storage,
Matplotlib	Data visualisation,
IPywidgets	Interactive currency converter,
Google Colab	Development environment,
GitHub Actions,
Schedule automatic data collection

4. Data Collection and Preprocessing

The system requests EUR-based exchange rates from ExchangeRate-API. The JSON response is processed to extract the exchange rates for USD, GBP, INR, CAD and AUD.

Data is organised into a structured table containing the date, base currency, target currency, exchange rate and collection timestamp.

Missing values, duplicate records and invalid exchange rates are handled before storage.

5. SQLite Database

The database is named Currency_Exchange.db, and its main table is exchange_rates.

The table uses the combination of date, base currency and target currency as its primary key. This helps prevent duplicate exchange rate records for the same day and currency pair.

6. Data Analysis

The project includes analysis of historical currency rates, including daily percentage changes, seven-day and thirty-day moving averages, and highest and lowest recorded rates.

These calculations help identify changes and patterns in currency exchange rates over time.

7. Automated Data Collection

GitHub Actions is configured to run the Python data collection script on a daily schedule.

The workflow retrieves exchange rates, updates historical data and commits the generated files to the GitHub repository.

8. Testing

Unit tests are designed to check duplicate removal, invalid-value handling, inverse exchange rate calculation and error handling.

Integration tests are designed to check the interaction between the interface, Python conversion logic and SQLite database.

The project also provides an interactive currency converter through ipywidgets.

Pipeline Workflow
Data Collection → JSON Data Loading → DataFrame Conversion → Data Cleaning → Data Validation → Inverse Exchange Rate Calculation → SQLite Database Storage → Data Retrieval → Data Visualisation → Currency Conversion → Unit Testing and Error Handling.

9. Conclusion

This project demonstrates the use of JSON APIs, Python, data preprocessing, database management, automated workflows and software testing in a currency exchange application.

The system provides a foundation for collecting and analysing historical exchange rates and allows users to perform currency conversions using stored data.

ai link-https://chatgpt.com/share/6b2535ac-4790-83eb-9315-495eae2f6701

data source-https://www.exchangerate-api.com/
